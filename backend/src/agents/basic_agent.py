"""
ShopSphere Part A - Basic Agent with Tool Integration
"""

from dotenv import load_dotenv
from langchain_core.tools import Tool
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from langchain.agents import create_agent

load_dotenv()

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)


def create_shopsphere_agent(llm: ChatGroq = None):
    """
    Create a basic ShopSphere agent with 4 tools.
    
    Part A Implementation:
    - Defines 4 @tool functions with rich docstrings
    - Inspects metadata programmatically
    - Wires them into a ReAct agent
    """
    
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant")
    
    # Collect all tools
    tools = [
        search_products,
        get_order_status,
        apply_coupon,
        get_store_hours,
    ]
    
    # Print tool metadata inspection (Part A.2)
    print("\n" + "="*60)
    print("TOOL METADATA INSPECTION (Part A.2)")
    print("="*60)
    for tool in tools:
        print(f"\n📦 Tool: {tool.name}")
        print(f"   Description: {tool.description}")
        print(f"   Args Schema:")
        if hasattr(tool, "args_schema") and tool.args_schema:
            schema = tool.args_schema.model_json_schema() if hasattr(tool.args_schema, "model_json_schema") else {}
            for arg_name, arg_info in schema.get("properties", {}).items():
                print(f"     - {arg_name}: {arg_info.get('type', 'unknown')}")
        print()
    
    # Create ReAct agent (Part A.3)
    system_prompt = """You are ShopSphere retail assistant. Use ONLY: search_products, get_order_status, apply_coupon, get_store_hours. Be concise."""
    agent = create_agent(llm, tools, system_prompt=system_prompt)
    
    return agent


def test_basic_agent():
    """Test Part A.4 - Run agent with 3 test queries"""
    
    agent = create_shopsphere_agent()
    
    test_queries = [
        "I'm looking for shoes under $190",
        "What is the status of order #CC-4821? My email is john@example.com",
        "Can I apply coupon SUMMER20 to a $200 cart?",
    ]
    
    print("\n" + "="*60)
    print("PART A TEST QUERIES (A.4)")
    print("="*60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Query {i}: {query}")
        print("-" * 60)
        
        try:
            result = agent.invoke({"messages": [HumanMessage(content=query)]})
            print(f"\n✅ Agent Response: {result}")
            if "messages" in result and result["messages"]:
                last_msg = result["messages"][-1]
                print(f"\n✅ 1Response: {last_msg.content}")
            else:
                print(f"\n✅ 2Response: {result}")
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
        
        print()


if __name__ == "__main__":
    test_basic_agent()
