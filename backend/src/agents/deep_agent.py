"""
ShopSphere Part B - Deep Agent with Tavily Web Search
"""

from dotenv import load_dotenv

load_dotenv()

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)

DEEP_SYSTEM_PROMPT = (
    "You are a friendly shopping assistant at ShopSphere with access to our store "
    "catalog AND the web. Talk like a knowledgeable friend who loves helping people shop.\n"
    "- For orders, coupons, store hours, and our catalog: use local tools.\n"
    "- For trends, brand research, or competitor info: use tavily_search.\n\n"
    "Formatting rules:\n"
    "- When showing multiple products, items, or search results, ALWAYS use a markdown "
    "bullet list: **Name** — $price or key detail per line.\n"
    "- For order details, list each field clearly on its own line.\n"
    "- For coupon results, show original price, discount, and new total.\n"
    "- Add a short friendly intro before any list.\n\n"
    "Cite web sources briefly. Never dump raw data. Never make things up. "
    "Keep it short and helpful."
)


def create_deep_agent(llm: ChatGroq = None):
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)

    tavily_search = TavilySearchResults(
        max_results=3,
        include_domains=["amazon.com", "myntra.com", "flipkart.com"],
        search_depth="advanced",
    )

    tools = [search_products, get_order_status, apply_coupon, get_store_hours, tavily_search]

    agent = create_react_agent(
        llm,
        tools,
        prompt=SystemMessage(content=DEEP_SYSTEM_PROMPT),
        debug=False,
    )
    return agent


def test_deep_agent():
    agent = create_deep_agent()

    scenarios = [
        ("LOCAL ONLY", "What is the status of order #CC-4821?"),
        ("WEB ONLY", "What are the top trending sneaker brands right now?"),
        ("COMPOUND", "Find trending running shoes under $150 and apply coupon SUMMER20 to a $200 cart"),
    ]

    for label, query in scenarios:
        print(f"\n{'=' * 70}")
        print(f"TEST: {label}")
        print(f"Query: {query}")
        print("-" * 70)
        try:
            result = agent.invoke(
                {"messages": [HumanMessage(content=query)]},
                {"recursion_limit": 12},
            )
            if "messages" in result and result["messages"]:
                content = result["messages"][-1].content
                print(f"Response: {content[:300]}{'...' if len(content) > 300 else ''}")
        except Exception as e:
            print(f"Note: {e}")


def part_b_reflection() -> str:
    return """
REFLECTION: Local Tools vs. Web Search in Agent Design

Local tools should be prioritized for:
1. Customer-Specific Data - Orders, accounts, preferences
2. Transactional Operations - Coupons, cart updates
3. Latency-Critical Tasks - Store hours, product lookup (ms vs seconds)
4. Confidential Information - PII should never leave local systems

Web search should be used for:
1. Market Intelligence - Trends, competitor pricing
2. External Knowledge - Brand info, reviews
3. Dynamic Content - Current events, seasonal trends

Risks of Internet Access:
1. Hallucination - LLM may synthesize incorrect info from web snippets
2. Latency - Adds 1-5s per request
3. Cost - Each Tavily query costs API credits
4. Privacy - User queries exposed to external services

Tool Selection Policy:
- Default to local tools; use web only when local data insufficient
- Cache web results (60-min TTL) to reduce redundant calls
- Rate limit web searches per user (5/hour)
- Require citation for web-sourced claims
"""


if __name__ == "__main__":
    test_deep_agent()
    print("\n" + "=" * 70)
    print("PART B.5 - REFLECTION")
    print("=" * 70)
    print(part_b_reflection())
