#!/usr/bin/env python3
"""
JarDIYn Agent Backend (P3)
Claude agent loop with live tools: geocoding + NWS weather
Deployed on Render/Railway
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import anthropic
import os
import json
import httpx
from typing import Optional
import logging

# Setup logging (stderr, not stdout, for STDIO safety)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="JarDIYn Agent Backend", version="3.0.0")

# Enable CORS for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Anthropic client
api_key = os.environ.get("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable not set")

client = anthropic.Anthropic(api_key=api_key)

# ============================================================================
# GROUNDING: Domain knowledge injected at runtime
# ============================================================================

GARDEN_DOMAIN_PRIMER = """
# Garden Domain Knowledge (Grounding)

## USDA Hardiness Zones
- Zone 3a: -40 to -35°F (Minnesota, Montana)
- Zone 4a: -35 to -30°F (Wisconsin, Michigan)
- Zone 5a: -20 to -15°F (Ohio, Illinois)
- Zone 6a: -10 to -5°F (Pennsylvania, Colorado)
- Zone 6b: -5 to 0°F
- Zone 7a: 0 to 5°F (North Carolina, Tennessee)
- Zone 7b: 5 to 10°F (Virginia, Arkansas)
- Zone 8a: 10 to 15°F (Texas, Louisiana)
- Zone 9a: 20 to 25°F (Southern California, Arizona)
- Zone 9b: 25 to 30°F (Southern Florida, Southern California)

## Plant Zone Requirements (examples)
- Mango: Zone 9b minimum
- Blueberry: Zone 4a, needs acidic soil (pH 4.5-5.5)
- Tomato: Zone 3a, but frost-tender (annual)
- Coneflower: Zone 3a, native, drought-tolerant
- Oak: Zone 4a+, native, long-lived
- Maple: Zone 3a+, native

## Frost Dates (when to plant tender annuals)
- Spring frost dates: Last frost before which you cannot plant tender plants
- Fall frost dates: First frost after which tender plants die

## Soil Types
- Clay: Heavy, poor drainage, nutrient-rich
- Sandy: Poor water/nutrient retention, drains fast
- Loam: Ideal, balanced texture
- pH: Acidic (<7), Neutral (7), Alkaline (>7)

## Pests & Organic Remedies
- Aphids: Neem oil spray
- Spider mites: Insecticidal soap
- Powdery mildew: Sulfur dust
- Root rot: Improve drainage, reduce watering

## Organic Gardening Principles
- Native plants preferred
- No synthetic pesticides
- Soil health first
- Zone-correct planning
"""

# ============================================================================
# TOOLS: Handlers for Claude tool-use
# ============================================================================

def geocode_location(location: str) -> dict:
    """
    Convert city/ZIP to lat/lon using free Nominatim API
    This is a REAL tool that hits a live API
    """
    try:
        with httpx.Client() as client:
            response = client.get(
                "https://nominatim.openstreetmap.org/search",
                params={
                    "q": location,
                    "format": "json",
                    "limit": 1,
                },
                headers={"User-Agent": "jardiyn-agent/3.0"},
                timeout=10.0,
            )
            response.raise_for_status()
            results = response.json()

            if not results:
                return {
                    "success": False,
                    "error": f"Location '{location}' not found",
                }

            result = results[0]
            return {
                "success": True,
                "location": location,
                "latitude": float(result["lat"]),
                "longitude": float(result["lon"]),
                "display_name": result.get("display_name", ""),
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"Geocoding failed: {str(e)}",
        }


def get_forecast(latitude: float, longitude: float) -> dict:
    """
    Get weather forecast from NWS API
    This is a REAL tool that hits a live API
    """
    try:
        with httpx.Client() as client:
            # Get grid points
            points_response = client.get(
                f"https://api.weather.gov/points/{latitude},{longitude}",
                headers={"User-Agent": "jardiyn-agent/3.0"},
                timeout=10.0,
            )
            points_response.raise_for_status()
            points_data = points_response.json()

            forecast_url = points_data["properties"]["forecast"]
            if not forecast_url:
                return {"success": False, "error": "No forecast URL available"}

            # Get forecast
            forecast_response = client.get(
                forecast_url,
                headers={"User-Agent": "jardiyn-agent/3.0"},
                timeout=10.0,
            )
            forecast_response.raise_for_status()
            forecast_data = forecast_response.json()

            periods = forecast_data["properties"]["periods"][:5]  # Next 5 periods

            return {
                "success": True,
                "latitude": latitude,
                "longitude": longitude,
                "forecast": [
                    {
                        "name": p.get("name"),
                        "temperature": p.get("temperature"),
                        "unit": p.get("temperatureUnit"),
                        "windSpeed": p.get("windSpeed"),
                        "shortForecast": p.get("shortForecast"),
                    }
                    for p in periods
                ],
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"Forecast lookup failed: {str(e)}",
        }


def create_watering_schedule(
    location: str, plant_type: str, soil_type: str
) -> dict:
    """
    Create a watering schedule using current forecast
    Demonstrates tool chaining: calls geocode → forecast → reasoning
    """
    # First, geocode the location
    geocoded = geocode_location(location)
    if not geocoded["success"]:
        return {"success": False, "error": geocoded["error"]}

    # Then, get the forecast
    forecast = get_forecast(geocoded["latitude"], geocoded["longitude"])
    if not forecast["success"]:
        return {"success": False, "error": forecast["error"]}

    # Now reason about watering based on forecast
    # This combines tools + domain knowledge
    return {
        "success": True,
        "location": location,
        "plant_type": plant_type,
        "soil_type": soil_type,
        "forecast_available": True,
        "recommendation": (
            "Based on the forecast and soil type, create a watering plan. "
            "See forecast details above."
        ),
        "forecast": forecast["forecast"],
    }


def dispatch_tool(tool_name: str, tool_input: dict) -> str:
    """
    Dispatch tool calls from Claude to handlers
    The MODEL decides which tool to call (autonomous)
    """
    if tool_name == "geocode_location":
        result = geocode_location(tool_input.get("location", ""))
    elif tool_name == "get_forecast":
        result = get_forecast(
            tool_input.get("latitude", 0.0), tool_input.get("longitude", 0.0)
        )
    elif tool_name == "create_watering_schedule":
        result = create_watering_schedule(
            tool_input.get("location", ""),
            tool_input.get("plant_type", ""),
            tool_input.get("soil_type", ""),
        )
    else:
        result = {"error": f"Unknown tool: {tool_name}"}

    return json.dumps(result)


# ============================================================================
# TOOL DEFINITIONS: Schemas that Claude sees
# ============================================================================

TOOLS = [
    {
        "name": "geocode_location",
        "description": "Convert a city name or ZIP code to latitude/longitude. Uses OpenStreetMap Nominatim API (live).",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name or ZIP code, e.g. 'Grand Rapids, MI' or '49503'",
                }
            },
            "required": ["location"],
        },
    },
    {
        "name": "get_forecast",
        "description": "Get weather forecast for a lat/lon pair from NWS API (live). Use geocode_location first to get coordinates.",
        "input_schema": {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number",
                    "description": "Latitude",
                },
                "longitude": {
                    "type": "number",
                    "description": "Longitude",
                },
            },
            "required": ["latitude", "longitude"],
        },
    },
    {
        "name": "create_watering_schedule",
        "description": "Create a watering schedule for a plant in a location. Chains geocode_location → get_forecast → reasoning.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City or ZIP code",
                },
                "plant_type": {
                    "type": "string",
                    "description": "Plant name, e.g. 'tomato', 'blueberry'",
                },
                "soil_type": {
                    "type": "string",
                    "description": "Soil type: clay, sandy, loam",
                },
            },
            "required": ["location", "plant_type", "soil_type"],
        },
    },
]

# ============================================================================
# SYSTEM PROMPT: Defines agent role and constraints (runtime injection)
# ============================================================================

SYSTEM_PROMPT = f"""You are JarDIYn, a garden design copilot. You help gardeners plan sustainable, zone-correct gardens.

Your capabilities:
- You can look up weather forecasts for locations
- You can create watering schedules
- You have domain knowledge about USDA zones, frost dates, pests, and soil

Your constraints:
- Always prefer native plants and organic methods
- Always check USDA zone compatibility before recommending plants
- Always ground recommendations in the user's location and soil
- Be honest about limitations (you can't see images, only text descriptions)
- When uncertain, say so

Domain Knowledge (grounding):
{GARDEN_DOMAIN_PRIMER}

When the user asks about a location or weather, use the geocode_location and get_forecast tools to get real data.
When they ask for a watering plan, use create_watering_schedule.

Respond in clear, actionable advice. Always explain your reasoning."""


# ============================================================================
# AGENT LOOP: Claude Messages API with tool-use
# ============================================================================

def run_agent(user_message: str, garden_profile: Optional[dict] = None) -> dict:
    """
    Run the Claude agent loop
    - Model decides which tools to call (autonomous)
    - Loop until model returns end_turn
    - Return full message trace and final response
    """
    
    messages = []
    
    # Build initial user message with garden profile context
    profile_context = ""
    if garden_profile:
        profile_context = f"\n\nYour garden profile:\n{json.dumps(garden_profile, indent=2)}"
    
    messages.append({
        "role": "user",
        "content": user_message + profile_context,
    })
    
    logger.info(f"[AGENT] Starting loop with: {user_message[:100]}")
    
    # Agent loop
    iteration = 0
    max_iterations = 5  # Safety guard
    trace = []  # Full message history for evaluation
    
    while iteration < max_iterations:
        iteration += 1
        logger.info(f"[AGENT] Iteration {iteration}")
        
        # Call Claude
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        
        trace.append({
            "iteration": iteration,
            "role": "assistant",
            "response": response,
        })
        
        logger.info(f"[AGENT] Stop reason: {response.stop_reason}")
        
        # Check stop reason
        if response.stop_reason == "end_turn":
            # Model finished, extract final text
            final_text = ""
            for block in response.content:
                if hasattr(block, "text"):
                    final_text += block.text
            
            logger.info("[AGENT] End turn reached")
            return {
                "success": True,
                "response": final_text,
                "iterations": iteration,
                "trace": trace,
            }
        
        if response.stop_reason == "tool_use":
            # Model wants to call tools
            # Process all tool_use blocks, then append results
            
            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input
                    tool_use_id = block.id
                    
                    logger.info(f"[AGENT] Tool call: {tool_name}")
                    logger.info(f"[AGENT] Input: {tool_input}")
                    
                    # Dispatch the tool
                    tool_result = dispatch_tool(tool_name, tool_input)
                    
                    logger.info(f"[AGENT] Result: {tool_result[:200]}")
                    
                    # Append assistant message with tool_use block
                    messages.append({
                        "role": "assistant",
                        "content": response.content,
                    })
                    
                    # Append tool result
                    messages.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tool_use_id,
                                "content": tool_result,
                            }
                        ],
                    })
                    
                    trace.append({
                        "iteration": iteration,
                        "tool_name": tool_name,
                        "tool_input": tool_input,
                        "tool_result": tool_result,
                    })
        else:
            # Unexpected stop reason
            logger.error(f"[AGENT] Unexpected stop reason: {response.stop_reason}")
            return {
                "success": False,
                "error": f"Unexpected stop reason: {response.stop_reason}",
                "trace": trace,
            }
    
    return {
        "success": False,
        "error": f"Max iterations ({max_iterations}) reached",
        "trace": trace,
    }


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "service": "JarDIYn Agent Backend (P3)"}


@app.post("/agent/chat")
async def agent_chat(
    message: str,
    garden_profile: Optional[dict] = None,
):
    """
    Send a message to the agent
    - message: User's question/request
    - garden_profile: Optional garden context (zone, soil, etc.)
    
    Returns: Agent's response + full trace (for evaluation)
    """
    try:
        if not message or len(message.strip()) < 3:
            raise HTTPException(status_code=400, detail="Message too short")
        
        result = run_agent(message, garden_profile)
        
        return {
            "success": result.get("success", False),
            "response": result.get("response", ""),
            "error": result.get("error"),
            "iterations": result.get("iterations", 0),
            "trace_length": len(result.get("trace", [])),
            # Full trace available for evaluation/debugging
            "trace": result.get("trace", []),
        }
    except Exception as e:
        logger.error(f"[ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/test")
async def test_tools():
    """Test that tools work"""
    return {
        "geocode": geocode_location("Grand Rapids, MI"),
        "forecast": get_forecast(42.96336, -85.66534),
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
