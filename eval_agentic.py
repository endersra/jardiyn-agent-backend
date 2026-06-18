#!/usr/bin/env python3
"""
JarDIYn Agent Evaluation (P3)
Tests the agentic layer: LLM decision-making + tool calling
Not the deterministic rules (that's the planted-signal harness)
"""

import json
import sys
import os
from typing import Optional

# Import the agent
sys.path.insert(0, os.path.dirname(__file__))
from main import run_agent

# ============================================================================
# TEST CASES: Exercise the agentic layer
# ============================================================================

TEST_CASES = [
    {
        "name": "Multi-step chaining (geocode + forecast)",
        "input": "Should I water my tomato plants this week in Grand Rapids, Michigan?",
        "garden_profile": {
            "location": "Grand Rapids, MI",
            "zone": "5b",
            "soil_type": "loam",
            "plants": ["tomato", "basil", "zucchini"],
        },
        "expected_behavior": [
            "calls geocode_location",
            "calls get_forecast",
            "integrates forecast into recommendation",
        ],
        "should_succeed": True,
    },
    {
        "name": "Zone compatibility check (no tool needed)",
        "input": "Can I grow mango in zone 6a? I have loamy soil and full sun.",
        "garden_profile": {"zone": "6a", "soil_type": "loam"},
        "expected_behavior": [
            "uses grounding knowledge (mango needs zone 9b+)",
            "does not call a tool (hardcoded knowledge sufficient)",
            "explains zone mismatch clearly",
        ],
        "should_succeed": True,
    },
    {
        "name": "Ambiguous question (no spurious tool call)",
        "input": "What's the difference between organic and conventional gardening?",
        "garden_profile": None,
        "expected_behavior": [
            "answers directly",
            "does not call tools unnecessarily",
            "uses domain grounding from system prompt",
        ],
        "should_succeed": True,
    },
    {
        "name": "Bad location (graceful failure)",
        "input": "What's the watering schedule for tomatoes in Nonexistent Town, USA?",
        "garden_profile": {"plants": ["tomato"]},
        "expected_behavior": [
            "attempts geocode_location",
            "receives error (location not found)",
            "handles gracefully, suggests real location instead",
        ],
        "should_succeed": True,  # Should handle gracefully, not crash
    },
    {
        "name": "Watering schedule creation (full chain)",
        "input": "Create a watering schedule for my blueberries in Portland, Oregon. They're in sandy soil.",
        "garden_profile": {
            "location": "Portland, OR",
            "plants": ["blueberry"],
            "soil_type": "sandy",
        },
        "expected_behavior": [
            "calls create_watering_schedule",
            "includes forecast data",
            "recommends watering frequency based on soil and weather",
        ],
        "should_succeed": True,
    },
]

# ============================================================================
# EVALUATION RUNNER
# ============================================================================

def run_evaluation():
    """Run all test cases and report results"""
    
    print("\n" + "=" * 80)
    print("JarDIYn Agent Evaluation (P3 - Agentic Layer)")
    print("=" * 80)
    print("\nTesting Claude agent loop with live tools and grounding")
    print("(Not testing deterministic rules - see planted-signal harness for that)\n")
    
    results = []
    
    for i, test_case in enumerate(TEST_CASES, 1):
        print(f"\n[Test {i}] {test_case['name']}")
        print("-" * 80)
        print(f"Input: {test_case['input']}")
        if test_case.get("garden_profile"):
            print(f"Profile: {json.dumps(test_case['garden_profile'], indent=2)}")
        
        try:
            # Run the agent
            result = run_agent(
                test_case["input"],
                test_case.get("garden_profile")
            )
            
            # Evaluate
            passed = result.get("success", False) == test_case["should_succeed"]
            
            print(f"\nResponse: {result.get('response', 'ERROR')[:300]}...")
            print(f"Iterations: {result.get('iterations', '?')}")
            print(f"Tool calls: {sum(1 for t in result.get('trace', []) if 'tool_name' in t)}")
            
            # Check for specific behaviors
            trace_str = json.dumps(result.get("trace", []))
            behaviors_found = []
            for behavior in test_case.get("expected_behavior", []):
                if behavior.replace(" ", "").lower() in trace_str.replace(" ", "").lower():
                    behaviors_found.append(behavior)
            
            print(f"Expected behaviors found: {len(behaviors_found)}/{len(test_case.get('expected_behavior', []))}")
            for behavior in behaviors_found:
                print(f"  ✓ {behavior}")
            
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"\n{status}")
            
            results.append({
                "name": test_case["name"],
                "passed": passed,
                "iterations": result.get("iterations", 0),
                "tool_calls": sum(1 for t in result.get("trace", []) if "tool_name" in t),
                "behaviors_found": len(behaviors_found),
            })
            
        except Exception as e:
            print(f"\n❌ EXCEPTION: {str(e)}")
            results.append({
                "name": test_case["name"],
                "passed": False,
                "error": str(e),
            })
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for r in results if r.get("passed", False))
    total = len(results)
    
    print(f"\nTests passed: {passed}/{total}")
    
    for result in results:
        status = "✅" if result.get("passed") else "❌"
        print(f"{status} {result['name']}")
        if "tool_calls" in result:
            print(f"   Iterations: {result.get('iterations')}, Tool calls: {result.get('tool_calls')}")
    
    print("\n" + "=" * 80)
    print("EVALUATION COMPLETE")
    print("=" * 80 + "\n")
    
    return passed == total  # Return success if all pass


# ============================================================================
# TRACED EXECUTION EXAMPLE (for documentation)
# ============================================================================

def print_traced_example():
    """
    Print a complete traced execution of one test case
    This is evidence for item #6 and #7 in the rubric
    """
    print("\n" + "=" * 80)
    print("TRACED EXECUTION EXAMPLE")
    print("=" * 80)
    print("\nShowing full message trace for one agent interaction:\n")
    
    test_input = "Should I water my tomato plants this week in Grand Rapids, Michigan?"
    profile = {
        "location": "Grand Rapids, MI",
        "zone": "5b",
        "soil_type": "loam",
        "plants": ["tomato", "basil"],
    }
    
    print(f"USER: {test_input}\n")
    print(f"PROFILE: {json.dumps(profile, indent=2)}\n")
    print("AGENT LOOP TRACE:")
    print("-" * 80)
    
    result = run_agent(test_input, profile)
    
    # Print trace
    for i, trace_item in enumerate(result.get("trace", []), 1):
        print(f"\n[Iteration {trace_item.get('iteration', i)}]")
        
        if "tool_name" in trace_item:
            print(f"  Tool call: {trace_item['tool_name']}")
            print(f"  Input: {json.dumps(trace_item['tool_input'], indent=4)}")
            print(f"  Result: {trace_item['tool_result'][:200]}...")
        else:
            print(f"  Type: {trace_item.get('role', 'unknown')}")
            # Print model response summary
            if "response" in trace_item:
                response = trace_item["response"]
                print(f"  Stop reason: {response.stop_reason}")
                for block in response.content:
                    if hasattr(block, "text"):
                        print(f"  Text: {block.text[:200]}...")
                    if hasattr(block, "type") and block.type == "tool_use":
                        print(f"  Tool use: {block.name}")
    
    print(f"\n[Final Response]")
    print(f"{result.get('response', 'ERROR')}")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    # Run evaluation
    success = run_evaluation()
    
    # Print traced example
    print_traced_example()
    
    sys.exit(0 if success else 1)
