"""
ShopSphere Part A - Basic Agent with Tool Integration
"""

from dotenv import load_dotenv

load_dotenv()

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)

BASIC_SYSTEM_PROMPT = (
    "You are a friendly shopping assistant at ShopSphere. "
    "Talk like a helpful store associate — warm, natural, and conversational.\n\n"
    "Formatting rules:\n"
    "- When showing multiple products or items, ALWAYS use a markdown bullet list with "
    "one item per line: **Name** — $price (in stock / out of stock)\n"
    "- For order details, list each field on its own line: Status, Items, Total, Tracking.\n"
    "- For coupon results, clearly show: original price, discount %, savings, and new total.\n"
    "- Add a short friendly intro before any list (e.g. 'Here's what I found!').\n\n"
    "Never dump raw JSON. Never invent data. "
    "If nothing matches, be honest and suggest alternatives. "
    "Keep answers short."
)

BASIC_TOOLS = [search_products, get_order_status, apply_coupon, get_store_hours]


def create_shopsphere_agent(llm: ChatGroq = None):
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)

    agent = create_react_agent(
        llm,
        BASIC_TOOLS,
        prompt=SystemMessage(content=BASIC_SYSTEM_PROMPT),
        debug=False,
    )
    return agent


def inspect_tools():
    """Print tool metadata for debugging."""
    print("\n" + "=" * 60)
    print("TOOL METADATA INSPECTION")
    print("=" * 60)
    for tool in BASIC_TOOLS:
        print(f"\nTool: {tool.name}")
        print(f"  Description: {tool.description}")
        if hasattr(tool, "args_schema") and tool.args_schema:
            schema = tool.args_schema.model_json_schema()
            for arg_name, arg_info in schema.get("properties", {}).items():
                print(f"  - {arg_name}: {arg_info.get('type', 'unknown')}")


def test_basic_agent():
    inspect_tools()

    agent = create_shopsphere_agent()

    test_queries = [
        "I'm looking for shoes under $190",
        "What is the status of order #CC-4821? My email is john@example.com",
        "Can I apply coupon SUMMER20 to a $200 cart?",
    ]

    print("\n" + "=" * 60)
    print("PART A TEST QUERIES")
    print("=" * 60)

    for i, query in enumerate(test_queries, 1):
        print(f"\nQuery {i}: {query}")
        print("-" * 60)
        try:
            result = agent.invoke(
                {"messages": [HumanMessage(content=query)]},
                {"recursion_limit": 10},
            )
            if "messages" in result and result["messages"]:
                print(f"Response: {result['messages'][-1].content}")
            else:
                print(f"Response: {result}")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    test_basic_agent()
