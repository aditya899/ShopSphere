"""
ShopSphere Part B - Deep Agent with Tavily Web Search
"""
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
# from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Optional

load_dotenv()

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)


def create_deep_agent(llm: ChatGroq = None):
    """
    Create a deep agent with Tavily web search integration.
    
    Part B Implementation:
    - Integrates TavilySearchResults as a 5th tool
    - Enables both local tools and internet search
    - Supports multi-hop reasoning with web data
    """
    
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant")
    
    # Initialize Tavily search tool (Part B.1)
    tavily_search = TavilySearchResults(
        max_results=3,
        include_domains=["amazon.com", "myntra.com", "flipkart.com", "retail.com"],
        search_depth="advanced",
    )
    
    # Collect all tools - local + web search
    tools = [
        search_products,      # Local tool
        get_order_status,     # Local tool
        apply_coupon,         # Local tool
        get_store_hours,      # Local tool
        tavily_search,        # Web search tool
    ]
    
    system_prompt = """You are ShopSphere, an intelligent retail assistant with access to both local data and the internet.

Your capabilities:
1. LOCAL ONLY: Product search, order tracking, coupons, store info from our database
2. INTERNET: Real-time market research, trending products, competitor pricing, brand information

Decision Logic:
- Use local tools for customer-specific queries (orders, accounts)
- Use Tavily search for market research and trending products
- For compound queries, chain local and web tools

Tool Selection Reasoning:
- "What's trending?" → Use Tavily
- "My order status?" → Use get_order_status
- "Trending shoes under $150?" → Use Tavily + search_products

Always cite sources from web searches and validate against local data."""
    
    agent = create_agent(
        llm,
        tools,
        system_prompt=system_prompt,
    )
    
    return agent


def test_deep_agent():
    """
    Test Part B - Multiple query scenarios:
    B.2: Local only
    B.3: Internet only
    B.4: Compound (multi-tool)
    """
    
    agent = create_deep_agent()
    
    # Part B.2 - Local only query
    print("\n" + "="*70)
    print("PART B.2 - LOCAL ONLY QUERY TEST")
    print("="*70)
    
    local_query = "What is the status of order #CC-4821?"
    print(f"\n🔍 Query: {local_query}")
    print("Expected: Should use get_order_status, NOT Tavily")
    print("-" * 70)
    
    try:
        result = agent.invoke({"messages": [HumanMessage(content=local_query)]})
        if "messages" in result and result["messages"]:
            last_msg = result["messages"][-1]
            print(f"\n✅ Response: {last_msg.content}")
        else:
            print(f"\n✅ Response: {result}")
    except Exception as e:
        print(f"\n⚠️ Note: {str(e)}")
    
    # Part B.3 - Internet only query
    print("\n" + "="*70)
    print("PART B.3 - INTERNET ONLY QUERY TEST")
    print("="*70)
    
    web_query = "What are the top trending sneaker brands right now in 2024?"
    print(f"\n🔍 Query: {web_query}")
    print("Expected: Should use TavilySearchResults")
    print("-" * 70)
    
    try:
        result = agent.invoke({"messages": [HumanMessage(content=web_query)]})
        if "messages" in result and result["messages"]:
            last_msg = result["messages"][-1]
            print(f"\n✅ Response (summarized): {str(last_msg.content)[:200]}...")
        else:
            print(f"\n✅ Response: {result}")
    except Exception as e:
        print(f"\n⚠️ Note: {str(e)}")
    
    # Part B.4 - Compound multi-tool query
    print("\n" + "="*70)
    print("PART B.4 - COMPOUND MULTI-TOOL QUERY TEST")
    print("="*70)
    
    compound_query = "Find me trending running shoes under $150 and apply coupon SUMMER20 to a $200 cart"
    print(f"\n🔍 Query: {compound_query}")
    print("Expected: Should chain Tavily → search_products → apply_coupon")
    print("-" * 70)
    
    try:
        result = agent.invoke({"messages": [HumanMessage(content=compound_query)]})
        if "messages" in result and result["messages"]:
            last_msg = result["messages"][-1]
            print(f"\n✅ Response: {last_msg.content}")
        else:
            print(f"\n✅ Response: {result}")
    except Exception as e:
        print(f"\n⚠️ Note: {str(e)}")


def part_b_reflection() -> str:
    """Part B.5 - 200-word reflection on local vs web search"""
    
    return """
REFLECTION: Local Tools vs. Web Search in Agent Design

When Should an Agent Prefer Local Tools vs. Web Search?

Local tools should be prioritized for:
1. **Customer-Specific Data** - Orders, accounts, personal preferences stored locally
2. **Transactional Operations** - Applying coupons, updating carts, confirmations
3. **Latency-Critical Tasks** - Store hours, immediate product lookup (ms vs seconds)
4. **Confidential Information** - Personal data should never leave local systems

Web search should be used for:
1. **Market Intelligence** - Trending products, competitor analysis, price benchmarking
2. **External Knowledge** - Brand information, reviews, real-time availability
3. **Dynamic Content** - Current events, seasonal trends, stock market data

Risks of Internet Access:
1. **Hallucination Risk** - LLM might synthesize incorrect information
2. **Latency** - Web search adds 1-5 seconds per request
3. **Cost** - Each Tavily query costs API credits
4. **Privacy** - User queries and data exposure to external services
5. **Citation Accuracy** - Retrieved data may be outdated or unreliable

Tool Selection Policy:
- Default to local tools
- Check query intent (customer-specific vs market research)
- Cache web search results (60-minute TTL)
- Implement confidence scoring for web results
- Require citation validation before surfacing web data
- Fall back to local tools if web search fails
- Rate limit web searches per user (5/hour)
    """


if __name__ == "__main__":
    test_deep_agent()
    print("\n" + "="*70)
    print("PART B.5 - REFLECTION")
    print("="*70)
    print(part_b_reflection())
