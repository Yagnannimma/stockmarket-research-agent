import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.graph.nodes import call_researcher, execute_tools
from src.graph.edges import route_after_researcher
from langchain_core.messages import HumanMessage

# Load local environment variables
load_dotenv()

def build_agent_graph():
    # Initialize the workflow graph with our custom State schema
    workflow = StateGraph(AgentState)

    # Add the structural nodes
    workflow.add_node("researcher", call_researcher)
    workflow.add_node("tools", execute_tools)

    # Establish entry point
    workflow.set_entry_point("researcher")

    # Add conditional routing logic
    workflow.add_conditional_edges(
        "researcher",
        route_after_researcher,
        {
            "call_tools": "tools",
            "end": END
        }
    )

    # Direct edge: tools must always pipe back to the agent for synthesis
    workflow.add_edge("tools", "researcher")

    return workflow.compile()

if __name__ == "__main__":
    app = build_agent_graph()
    
    # Run a test loop query
    inputs = {"messages": [HumanMessage(content="What is the current state of Quantum Computing in 2026?")]}
    
    print("🤖 Agent execution loop initiated...")
    for output in app.stream(inputs):
        for key, value in output.items():
            print(f"\n--- Node Executed: {key} ---")
            print(value)