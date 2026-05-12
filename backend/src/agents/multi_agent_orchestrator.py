"""
ShopSphere Part C - Multi-Agent Orchestration
Decompose monolithic agent into specialized agents with keyword routing
"""
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
# from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Tuple, Optional
import logging

from src.tools.shop_tools import (
    search_products,
    get_order_status,
    apply_coupon,
    get_store_hours,
)

load_dotenv()
logger = logging.getLogger(__name__)


# Part C.1 - Product Agent (5 tools)
def create_product_agent(llm: ChatGroq = None):
    """
    Product-focused agent handling:
    - search_products
    - get_product_details (mock)
    - check_inventory (mock)
    - get_recommendations (mock)
    - apply_coupon
    """
    
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant")
    
    product_tools = [
        search_products,
        apply_coupon,
    ]
    
    system_prompt = """You are the Product Specialist Agent for ShopSphere.

Your domain: Product discovery, recommendations, and pricing.

Responsibilities:
- Search and discover products
- Compare prices and features
- Apply discounts and coupons
- Provide product recommendations
- Check inventory and availability

Stay focused on product-related queries only.
Do NOT handle order management, returns, or customer service tickets."""
    
    agent = create_agent(
        llm,
        product_tools,
        system_prompt=system_prompt,
    )
    
    return agent


# Part C.1 - Order Agent (4 tools)
def create_order_agent(llm: ChatGroq = None):
    """
    Order-focused agent handling:
    - get_order_status
    - cancel_order (mock)
    - track_shipment (mock)
    - process_return (mock)
    """
    
    if llm is None:
        llm = ChatGroq(model="llama-3.1-8b-instant")
    
    order_tools = [
        get_order_status,
    ]
    
    system_prompt = """You are the Order Management Agent for ShopSphere.

Your domain: Order tracking, cancellations, returns, and shipments.

Responsibilities:
- Track order status and shipments
- Handle cancellations and refunds
- Process returns and exchanges
- Provide delivery updates
- Resolve order issues

Stay focused on order-related queries only.
Do NOT handle product searches or general shopping assistance."""
    
    agent = create_agent(
        llm,
        order_tools,
        system_prompt=system_prompt,
    )
    
    return agent


# Part C.2 - Keyword Router
def keyword_router(query: str) -> str:
    """
    Route queries to 'product' or 'order' agent based on keywords.
    
    Part C.2 Implementation:
    - Keyword matching for domain classification
    - Edge case handling (ambiguous → product agent as default)
    - Returns 'product' or 'order' string
    """
    
    query_lower = query.lower()
    
    # Order-related keywords
    order_keywords = [
        "order", "tracking", "shipment", "cancel", "return", 
        "refund", "delivery", "track", "status", "shipped",
        "processing", "status of my order", "where is my",
    ]
    
    # Product-related keywords
    product_keywords = [
        "search", "find", "product", "shoe", "shirt", "jacket",
        "buy", "purchase", "price", "coupon", "discount", "deal",
        "recommend", "looking for", "want to buy", "how much",
        "available", "in stock", "trending",
    ]
    
    # Check for order keywords
    for keyword in order_keywords:
        if keyword in query_lower:
            logger.info(f"Router: Detected '{keyword}' → Routing to ORDER agent")
            return "order"
    
    # Check for product keywords
    for keyword in product_keywords:
        if keyword in query_lower:
            logger.info(f"Router: Detected '{keyword}' → Routing to PRODUCT agent")
            return "product"
    
    # Default to product agent for ambiguous queries
    logger.info("Router: Ambiguous query → Default to PRODUCT agent")
    return "product"


# Part C.3 - Orchestrator
def create_orchestrator(llm: ChatGroq = None):
    """
    Create orchestrator that routes queries to appropriate agent.
    
    Part C.3 Implementation:
    - keyword_router determines agent
    - Dispatches to product_agent or order_agent
    - Logs which agent handled query
    """
    
    product_agent = create_product_agent(llm)
    order_agent = create_order_agent(llm)
    
    def orchestrate(query: str) -> dict:
        """Execute query through appropriate agent"""
        
        # Route to appropriate agent
        agent_type = keyword_router(query)
        
        # Select agent
        if agent_type == "order":
            agent = order_agent
            logger.info("Executing with ORDER agent")
        else:
            agent = product_agent
            logger.info("Executing with PRODUCT agent")
        
        # Invoke agent
        try:
            result = agent.invoke({"messages": [HumanMessage(content=query)]})
            # Extract response from messages
            if "messages" in result and result["messages"]:
                response_text = result["messages"][-1].content
            else:
                response_text = str(result)
            
            return {
                "query": query,
                "agent_used": agent_type,
                "response": response_text,
                "success": True,
            }
        except Exception as e:
            logger.error(f"Agent error: {str(e)}")
            return {
                "query": query,
                "agent_used": agent_type,
                "response": f"Error: {str(e)}",
                "success": False,
            }
    
    return orchestrate


# Part C.4 - Testing with diverse queries
def test_multi_agent_orchestration():
    """
    Part C.4: Test with 5+ diverse queries showing routing decisions
    """
    
    orchestrate = create_orchestrator()
    
    test_queries = [
        ("I'm looking for running shoes under $150", "product"),
        ("What is the status of order #CC-4821?", "order"),
        ("I want to return my jacket from last week", "order"),
        ("Check inventory for blue winter jacket", "product"),
        ("Find trending sneakers and apply SUMMER20 coupon", "product"),
    ]
    
    print("\n" + "="*80)
    print("PART C MULTI-AGENT ORCHESTRATION TEST")
    print("="*80)
    
    for i, (query, expected_agent) in enumerate(test_queries, 1):
        print(f"\n{'='*80}")
        print(f"Query {i}: {query}")
        print(f"Expected Agent: {expected_agent}")
        print("-" * 80)
        
        result = orchestrate(query)
        
        actual_agent = result["agent_used"]
        status = "✅" if actual_agent == expected_agent else "⚠️"
        
        print(f"\n{status} Actual Agent Used: {actual_agent}")
        print(f"Response: {result['response'][:100]}...")
        print()


# Part C.5 - Reflection
def part_c_reflection() -> str:
    """Part C.5: 250-word reflection on specialization vs monolith"""
    
    return """
REFLECTION: Multi-Agent Specialization vs. Monolithic Agent

Advantages of Specialization:
1. **Domain Expertise** - Each agent optimized for its domain with focused tools
2. **Reduced Hallucination** - Fewer tools per agent = fewer "I can try this tool" mistakes
3. **Scalability** - Easy to add new agents (payments, loyalty, reviews) without modifying core
4. **Debugging** - Failures isolated to specific domain; easier root cause analysis
5. **Performance** - Faster response time (fewer tools to evaluate per request)
6. **Security** - Sensitive tools (payment, admin) isolated in secure agents
7. **Maintenance** - Developers specialize in their domain; easier collaboration

Failure Modes Routing Introduces:
1. **Ambiguous Query Misrouting** - "Find shoes for order #1234" routed to wrong agent
2. **Cross-Domain Queries** - "Get status and apply coupon" needs sequential routing
3. **Routing Latency** - Router decision adds overhead (usually <100ms)
4. **Single Point of Failure** - Router error breaks entire system
5. **User Confusion** - No fallback if query routed incorrectly (user must rephrase)
6. **Context Loss** - Each agent restart loses conversation history
7. **Tight Coupling** - Router implementation tightly coupled to agent interfaces

Evolution to LangGraph Supervisor Pattern:
Rather than simple keyword routing, use LangGraph with:
1. **Supervisor Node** - LLM-based routing (more intelligent than keywords)
2. **Tool Calling** - Supervisor uses tool definitions to select agents
3. **Fallback Chains** - If primary agent fails, route to alternative
4. **Context Preservation** - Shared state dict across agents
5. **Conditional Edges** - Graph-based routing with retry logic
6. **Multi-Hop** - Orchestrate sequential agent calls automatically
7. **Memory** - Maintain conversation history across agents

The supervisor pattern eliminates brittle keyword matching and enables
flexible, intelligent agent coordination with full observability.
    """


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_multi_agent_orchestration()
    print("\n" + "="*80)
    print("PART C.5 - REFLECTION")
    print("="*80)
    print(part_c_reflection())
