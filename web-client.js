/**
 * JarDIYn Agent Client (P3)
 * Calls deployed FastAPI backend with Claude agent loop
 * Replaces hardcoded mock data with live agentic reasoning
 */

// Backend URL - update this to your deployed Render URL
const AGENT_BACKEND_URL = 
  typeof process !== 'undefined' && process.env.AGENT_BACKEND_URL
    ? process.env.AGENT_BACKEND_URL
    : (window.__AGENT_BACKEND_URL__ || 'http://localhost:8000');

console.log(`[Agent] Using backend: ${AGENT_BACKEND_URL}`);

/**
 * Call the agent backend
 * Returns the agent's response + trace of tool calls and reasoning
 */
async function callAgent(userMessage, gardenProfile = null) {
  try {
    console.log(`[Agent] Sending: ${userMessage.substring(0, 100)}`);
    
    const response = await fetch(`${AGENT_BACKEND_URL}/agent/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: userMessage,
        garden_profile: gardenProfile,
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend error: ${response.status}`);
    }

    const data = await response.json();
    
    if (data.success) {
      console.log(`[Agent] ✓ Got response (${data.iterations} iterations, ${data.trace_length} trace items)`);
      return {
        success: true,
        response: data.response,
        iterations: data.iterations,
        trace: data.trace,
        tool_calls: data.trace.filter(t => 'tool_name' in t).length,
      };
    } else {
      console.error(`[Agent] ✗ Error: ${data.error}`);
      return {
        success: false,
        error: data.error,
      };
    }
  } catch (error) {
    console.error(`[Agent] ✗ Connection failed:`, error);
    return {
      success: false,
      error: `Connection failed: ${error.message}`,
    };
  }
}

/**
 * Helper: Format agent response for display
 */
export function formatAgentResponse(agentResult) {
  if (!agentResult.success) {
    return `Error: ${agentResult.error}`;
  }
  
  let output = agentResult.response;
  
  if (agentResult.tool_calls > 0) {
    output += `\n\n[Agent used ${agentResult.tool_calls} tool(s) in ${agentResult.iterations} iteration(s)]`;
  }
  
  return output;
}

/**
 * Helper: Print trace to console for debugging
 */
export function printTrace(trace) {
  console.group('[Agent Trace]');
  
  for (let i = 0; i < trace.length; i++) {
    const item = trace[i];
    
    if (item.tool_name) {
      console.log(`Iteration ${item.iteration}: Tool call`);
      console.log(`  Tool: ${item.tool_name}`);
      console.log(`  Input:`, item.tool_input);
      console.log(`  Result:`, JSON.parse(item.tool_result));
    } else {
      console.log(`Iteration ${item.iteration}: Model response`);
      console.log(`  Stop reason: ${item.response.stop_reason}`);
    }
  }
  
  console.groupEnd();
}

/**
 * Example: Ask about watering schedule
 */
export async function askAboutWatering(location, plantType, soilType) {
  const message = `I want to create a watering schedule for my ${plantType} plants in ${location}. The soil is ${soilType}. What should I do?`;
  const profile = {
    location,
    plants: [plantType],
    soil_type: soilType,
  };
  
  return callAgent(message, profile);
}

/**
 * Example: Ask about zone compatibility
 */
export async function askAboutPlant(plant, zone, soilType) {
  const message = `Can I grow ${plant} in zone ${zone}? I have ${soilType} soil. Is it compatible?`;
  const profile = {
    zone,
    soil_type: soilType,
  };
  
  return callAgent(message, profile);
}

/**
 * Generic chat interface
 */
export async function chat(message, gardenProfile = null) {
  return callAgent(message, gardenProfile);
}

/**
 * Test the backend connection
 */
export async function testBackend() {
  try {
    console.log(`[Agent] Testing connection to ${AGENT_BACKEND_URL}`);
    
    const response = await fetch(`${AGENT_BACKEND_URL}/health`);
    if (response.ok) {
      const data = await response.json();
      console.log('[Agent] ✓ Backend is healthy:', data);
      return { success: true, data };
    } else {
      console.error('[Agent] ✗ Backend health check failed');
      return { success: false, error: `HTTP ${response.status}` };
    }
  } catch (error) {
    console.error('[Agent] ✗ Cannot reach backend:', error);
    return { success: false, error: error.message };
  }
}

export default {
  callAgent,
  chat,
  askAboutWatering,
  askAboutPlant,
  formatAgentResponse,
  printTrace,
  testBackend,
};
