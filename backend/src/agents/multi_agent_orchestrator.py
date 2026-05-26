"""
ShopSphere Part C - Multi-Agent Orchestration
Specialized agents with keyword routing
"""

from dotenv import load_dotenv

load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
import logging

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)

logger = logging.getLogger(__name__)

ORDER_KEYWORDS = frozenset([
    "order", "tracking", "shipment", "cancel", "return",
    "refund", "delivery", "track", "status", "shipped",
    "processing", "where is my",
])

PRODUCT_KEYWORDS = frozenset([
    "search", "find", "product", "shoe", "shirt", "jacket",
    "buy", "purchase", "price", "coupon", "discount", "deal",
    "recommend", "looking for", "want to buy", "how much",
    "available", "in stock", "trending",
])


def create_product_agent(llm: ChatGroq = None):
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)

    return create_react_agent(
        llm,
        [search_products, apply_coupon],
        prompt=SystemMessage(
            content=(
                "You are a friendly product expert at ShopSphere. "
                "Help customers find products and apply discounts. "
                "Be warm and conversational.\n\n"
                "Formatting: When showing products, ALWAYS use a markdown bullet list — "
                "one per line: **Name** — $price (in stock / out of stock). "
                "For coupons, show original price, discount %, savings, and new total. "
                "Add a friendly intro before lists. "
                "Never dump raw JSON. Never invent products or prices."
            )
        ),
    )


def create_order_agent(llm: ChatGroq = None):
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)

    return create_react_agent(
        llm,
        [get_order_status, get_store_hours],
        prompt=SystemMessage(
            content=(
                "You are a friendly order support associate at ShopSphere. "
                "Help customers track orders and find store hours. "
                "Be reassuring and conversational.\n\n"
                "Formatting: For order details, list each field on its own line — "
                "Status, Items, Total, Tracking number. "
                "For store hours, clearly state open/close times and timezone. "
                "Add a friendly intro. "
                "Never make up order statuses or tracking numbers."
            )
        ),
    )


def keyword_router(query: str) -> str:
    """Route to 'product' or 'order' agent based on keyword matching."""
    query_lower = query.lower()

    for keyword in ORDER_KEYWORDS:
        if keyword in query_lower:
            logger.info(f"Router: '{keyword}' -> order")
            return "order"

    for keyword in PRODUCT_KEYWORDS:
        if keyword in query_lower:
            logger.info(f"Router: '{keyword}' -> product")
            return "product"

    logger.info("Router: ambiguous -> product (default)")
    return "product"


def create_orchestrator(llm: ChatGroq = None):
    """Create orchestrator that routes queries to the appropriate agent."""
    product_agent = create_product_agent(llm)
    order_agent = create_order_agent(llm)
    agents = {"product": product_agent, "order": order_agent}

    def orchestrate(query: str) -> dict:
        agent_type = keyword_router(query)
        agent = agents[agent_type]

        try:
            result = agent.invoke(
                {"messages": [HumanMessage(content=query)]},
                {"recursion_limit": 10},
            )
            response_text = ""
            if "messages" in result and result["messages"]:
                response_text = result["messages"][-1].content

            return {
                "query": query,
                "agent_used": agent_type,
                "response": response_text or str(result),
                "success": True,
            }
        except Exception as e:
            logger.error(f"Agent error: {e}")
            return {
                "query": query,
                "agent_used": agent_type,
                "response": f"Error: {e}",
                "success": False,
            }

    return orchestrate


def test_multi_agent_orchestration():
    orchestrate = create_orchestrator()

    test_queries = [
        ("I'm looking for running shoes under $150", "product"),
        ("What is the status of order #CC-4821?", "order"),
        ("I want to return my jacket from last week", "order"),
        ("Check inventory for blue winter jacket", "product"),
        ("Find trending sneakers and apply SUMMER20 coupon", "product"),
    ]

    print("\n" + "=" * 80)
    print("PART C MULTI-AGENT ORCHESTRATION TEST")
    print("=" * 80)

    for i, (query, expected) in enumerate(test_queries, 1):
        print(f"\nQuery {i}: {query}")
        print(f"Expected: {expected}")
        print("-" * 80)
        result = orchestrate(query)
        actual = result["agent_used"]
        match = "PASS" if actual == expected else "MISMATCH"
        print(f"[{match}] Routed to: {actual}")
        print(f"Response: {result['response'][:150]}...")


def part_c_reflection() -> str:
    return """
REFLECTION: Multi-Agent Specialization vs. Monolithic Agent

Advantages of Specialization:
1. Fewer tools per agent reduces hallucination and tool-selection errors
2. Smaller system prompts = fewer tokens per call
3. Isolated failure domains make debugging easier
4. Easy to scale by adding new specialized agents
5. Security: sensitive tools isolated in separate agents

Failure Modes:
1. Ambiguous queries can be misrouted (e.g., "shoes for order #1234")
2. Cross-domain queries need sequential routing
3. Router is a single point of failure
4. Context lost between agent handoffs

Evolution Path: Replace keyword routing with a LangGraph supervisor
that uses LLM-based intent classification for intelligent routing,
shared state for context preservation, and fallback chains for resilience.
"""


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_multi_agent_orchestration()
    print("\n" + "=" * 80)
    print("PART C.5 - REFLECTION")
    print("=" * 80)
    print(part_c_reflection())
