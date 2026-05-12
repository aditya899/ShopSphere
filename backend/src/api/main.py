"""
ShopSphere FastAPI Backend
Exposes agents as HTTP endpoints
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import logging
from datetime import datetime
from langchain_core.messages import HumanMessage

from src.agents.basic_agent import create_shopsphere_agent
from src.agents.deep_agent import create_deep_agent
from src.agents.multi_agent_orchestrator import create_orchestrator

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ShopSphere Agent API",
    description="Intelligent retail assistant with multi-agent orchestration",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
basic_agent = create_shopsphere_agent()
deep_agent = create_deep_agent()
orchestrator = create_orchestrator()


# Request/Response Models
class QueryRequest(BaseModel):
    query: str
    use_web_search: bool = False
    customer_email: Optional[str] = None
    order_id: Optional[str] = None


class QueryResponse(BaseModel):
    query: str
    response: str
    agent_type: str
    timestamp: str
    success: bool
    metadata: Optional[dict] = None


class HealthCheckResponse(BaseModel):
    status: str
    version: str
    agents_available: List[str]


# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Check API health and available agents"""
    return HealthCheckResponse(
        status="healthy",
        version="1.0.0",
        agents_available=["basic", "deep", "orchestrator"],
    )


# Query endpoint - Basic Agent
@app.post("/query/basic", response_model=QueryResponse)
async def query_basic(request: QueryRequest):
    """
    Query the basic ShopSphere agent (Part A)
    - search_products
    - get_order_status
    - apply_coupon
    - get_store_hours
    """
    try:
        result = basic_agent.invoke({"messages": [HumanMessage(content=request.query)]})
        
        # Extract response from messages
        if "messages" in result and result["messages"]:
            response_text = result["messages"][-1].content
        else:
            response_text = str(result)
        
        return QueryResponse(
            query=request.query,
            response=response_text,
            agent_type="basic",
            timestamp=datetime.now().isoformat(),
            success=True,
            metadata={
                "iterations": 1,
            },
        )
    except Exception as e:
        logger.error(f"Basic agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Query endpoint - Deep Agent (with web search)
@app.post("/query/deep", response_model=QueryResponse)
async def query_deep(request: QueryRequest):
    """
    Query the deep ShopSphere agent (Part B)
    - All basic tools +
    - Tavily web search
    """
    try:
        result = deep_agent.invoke({"messages": [HumanMessage(content=request.query)]})
        
        # Extract response from messages
        if "messages" in result and result["messages"]:
            response_text = result["messages"][-1].content
        else:
            response_text = str(result)
        
        return QueryResponse(
            query=request.query,
            response=response_text,
            agent_type="deep",
            timestamp=datetime.now().isoformat(),
            success=True,
            metadata={
                "web_search_enabled": True,
                "iterations": 1,
            },
        )
    except Exception as e:
        logger.error(f"Deep agent error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Query endpoint - Multi-Agent Orchestrator
@app.post("/query/orchestrator", response_model=QueryResponse)
async def query_orchestrator(request: QueryRequest):
    """
    Query the multi-agent orchestrator (Part C)
    - Automatically routes to:
      - Product Agent (search, pricing, coupons)
      - Order Agent (tracking, returns, cancellations)
    """
    try:
        result = orchestrator(request.query)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["response"])
        
        return QueryResponse(
            query=request.query,
            response=result["response"],
            agent_type=result["agent_used"],
            timestamp=datetime.now().isoformat(),
            success=True,
            metadata={
                "routing_agent": result["agent_used"],
                "routing_enabled": True,
            },
        )
    except Exception as e:
        logger.error(f"Orchestrator error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Product search endpoint
@app.post("/search/products")
async def search_products_endpoint(
    query: str,
    category: Optional[str] = None,
    max_price: Optional[float] = None,
):
    """Direct product search endpoint"""
    try:
        # Use basic agent for product search
        search_query = f"Search for {query}"
        if category:
            search_query += f" in category {category}"
        if max_price:
            search_query += f" with max price ${max_price}"
        
        result = basic_agent.invoke({"input": search_query})
        
        return {
            "success": True,
            "query": search_query,
            "result": result["output"],
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"Product search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Order tracking endpoint
@app.post("/orders/track")
async def track_order(order_id: str, email: str):
    """Track order by ID and email"""
    try:
        query = f"What is the status of order {order_id}? My email is {email}"
        result = basic_agent.invoke({"input": query})
        
        return {
            "success": True,
            "order_id": order_id,
            "result": result["output"],
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"Order tracking error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Coupon endpoint
@app.post("/coupons/apply")
async def apply_coupon(code: str, cart_total: float):
    """Apply coupon to cart"""
    try:
        query = f"Apply coupon {code} to a cart totaling ${cart_total}"
        result = basic_agent.invoke({"input": query})
        
        return {
            "success": True,
            "coupon": code,
            "cart_total": cart_total,
            "result": result["output"],
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"Coupon application error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Root endpoint
@app.get("/")
async def root():
    """API documentation and information"""
    return {
        "name": "ShopSphere Agent API",
        "version": "1.0.0",
        "description": "Intelligent retail assistant with LangChain agents",
        "endpoints": {
            "health": "GET /health",
            "basic_query": "POST /query/basic",
            "deep_query": "POST /query/deep (with web search)",
            "orchestrator_query": "POST /query/orchestrator (auto-routing)",
            "search_products": "POST /search/products",
            "track_order": "POST /orders/track",
            "apply_coupon": "POST /coupons/apply",
        },
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
    )
