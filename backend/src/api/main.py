"""
ShopSphere FastAPI Backend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from langchain_core.messages import HumanMessage
import logging
import time

from src.agents.basic_agent import create_shopsphere_agent
from src.agents.deep_agent import create_deep_agent
from src.agents.multi_agent_orchestrator import create_orchestrator
from src.guardrails.input_validator import input_validator, sanitize_input
from src.guardrails.output_filter import output_filter
from src.services.cache_manager import QueryCache
from src.services.session_manager import get_session_manager
from src.api.models import (
    QueryRequest,
    QueryResponse,
    HealthCheckResponse,
    ErrorResponse,
    AgentType,
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="ShopSphere Agent API",
    description="Intelligent retail assistant with multi-agent orchestration",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

basic_agent = create_shopsphere_agent()
deep_agent = create_deep_agent()
orchestrator = create_orchestrator()
cache = QueryCache(default_ttl=1800)
session_mgr = get_session_manager()


def _extract_response(result: dict) -> str:
    if "messages" in result and result["messages"]:
        return result["messages"][-1].content
    return str(result)


def _run_agent(query: str, agent_type: str) -> QueryResponse:
    """Shared pipeline: validate -> cache check -> invoke -> filter -> cache store."""
    clean_query = sanitize_input(query)

    is_valid, reason, details = input_validator(clean_query, check_pii=False)
    if not is_valid:
        raise HTTPException(status_code=400, detail=reason)

    cached = cache.get(clean_query, agent_type)
    if cached:
        return QueryResponse(
            query=clean_query,
            response=cached,
            agent_used=agent_type,
            session_id="",
            timestamp=datetime.now(),
            success=True,
            metadata={"cached": True},
            safety_status="safe",
        )

    start = time.time()

    if agent_type == AgentType.BASIC:
        result = basic_agent.invoke(
            {"messages": [HumanMessage(content=clean_query)]},
            {"recursion_limit": 10},
        )
        response_text = _extract_response(result)
    elif agent_type == AgentType.DEEP:
        result = deep_agent.invoke(
            {"messages": [HumanMessage(content=clean_query)]},
            {"recursion_limit": 12},
        )
        response_text = _extract_response(result)
    else:
        orch_result = orchestrator(clean_query)
        if not orch_result["success"]:
            raise HTTPException(status_code=500, detail=orch_result["response"])
        response_text = orch_result["response"]
        agent_type = orch_result["agent_used"]

    elapsed_ms = round((time.time() - start) * 1000)

    is_safe, filtered_response, safety_details = output_filter(response_text)
    safety_status = "safe" if is_safe else "filtered"

    cache.set(clean_query, agent_type, filtered_response, ttl=1800)

    return QueryResponse(
        query=clean_query,
        response=filtered_response,
        agent_used=agent_type,
        session_id="",
        timestamp=datetime.now(),
        success=True,
        metadata={"elapsed_ms": elapsed_ms, "cached": False},
        safety_status=safety_status,
    )


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    return HealthCheckResponse(
        status="healthy",
        version="1.0.0",
        agents_available=["basic", "deep", "orchestrator"],
        timestamp=datetime.now(),
    )


@app.post("/query/basic", response_model=QueryResponse)
async def query_basic(request: QueryRequest):
    try:
        return _run_agent(request.query, AgentType.BASIC)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Basic agent error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query/deep", response_model=QueryResponse)
async def query_deep(request: QueryRequest):
    try:
        return _run_agent(request.query, AgentType.DEEP)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Deep agent error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query/orchestrator", response_model=QueryResponse)
async def query_orchestrator(request: QueryRequest):
    try:
        return _run_agent(request.query, AgentType.ORCHESTRATOR)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Orchestrator error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {
        "name": "ShopSphere Agent API",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "basic_query": "POST /query/basic",
            "deep_query": "POST /query/deep",
            "orchestrator_query": "POST /query/orchestrator",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
