# ShopSphere — Architecture

## System Diagram

```
┌──────────────┐     HTTP      ┌──────────────────────────────────────────┐
│   Frontend   │──────────────▶│            Backend (FastAPI)             │
│  React/Vite  │◀──────────────│                                          │
│  :3000       │   JSON resp   │  ┌─────────────┐    ┌────────────────┐  │
└──────────────┘               │  │  Input       │    │  Output        │  │
                               │  │  Guardrails  │    │  Guardrails    │  │
                               │  │  - injection │    │  - PII filter  │  │
                               │  │  - length    │    │  - hallucinate │  │
                               │  └──────┬───────┘    └───────▲────────┘  │
                               │         │                     │          │
                               │         ▼                     │          │
                               │  ┌──────────────────────────┐ │          │
                               │  │    Agent Router           │ │          │
                               │  │  (Orchestrator)           │─┘          │
                               │  └──┬────────┬──────────┬───┘            │
                               │     │        │          │                │
                               │     ▼        ▼          ▼                │
                               │  ┌──────┐ ┌──────┐ ┌────────┐           │
                               │  │Basic │ │Deep  │ │Orchest.│           │
                               │  │Agent │ │Agent │ │Agent   │           │
                               │  │4tools│ │5tools│ │routes  │           │
                               │  └──┬───┘ └──┬───┘ └────────┘           │
                               │     │        │                           │
                               │     ▼        ▼                           │
                               │  ┌──────┐ ┌──────────┐                  │
                               │  │Local │ │Tavily    │                  │
                               │  │Tools │ │Web Search│                  │
                               │  └──┬───┘ └──────────┘                  │
                               └─────┼────────────────────────────────────┘
                                     │
                               ┌─────▼─────┐
                               │  Groq API  │
                               │  llama-3.1 │
                               └────────────┘
```

## Component Breakdown

| Component | Location | Responsibility |
|-----------|----------|---------------|
| **FastAPI Server** | `backend/src/api/main.py` | HTTP endpoints, CORS, request routing |
| **Pydantic Models** | `backend/src/api/models.py` | Request/response validation |
| **Basic Agent** | `backend/src/agents/basic_agent.py` | 4 local tools (products, orders, coupons, store hours) |
| **Deep Agent** | `backend/src/agents/deep_agent.py` | 5 tools (basic 4 + Tavily web search) |
| **Orchestrator** | `backend/src/agents/multi_agent_orchestrator.py` | Routes queries to the appropriate agent |
| **Input Guardrails** | `backend/src/guardrails/input_validator.py` | Injection detection (15+ patterns), length validation |
| **Output Guardrails** | `backend/src/guardrails/output_filter.py` | PII scrubbing (email, phone, SSN, CC), hallucination scoring |
| **Session Manager** | `backend/src/services/session_manager.py` | In-memory sessions with 15-min TTL auto-cleanup |
| **Shop Tools** | `backend/src/tools/shop_tools.py` | Tool implementations (search, orders, coupons, hours) |
| **Frontend App** | `frontend/src/App.jsx` | Chat UI, agent selection, message display |

## Data Flow

```
User query
  → Frontend POST /query/{agent_type}
    → Input guardrails (injection check, length limit)
      → Session lookup / create
        → Agent invocation (LangChain ReAct)
          → Tool execution (local and/or Tavily)
            → LLM reasoning (Groq llama-3.1-8b-instant)
          → Output guardrails (PII filter, hallucination score)
        → Session update
      → JSON response
    → Frontend renders message
```

## Key Architectural Decisions

| Decision | Choice | Alternative Rejected | Rationale |
|----------|--------|---------------------|-----------|
| Agent pattern | Multi-agent (3) | Monolithic single agent | Flexibility, cost control, separation of concerns |
| Security | Guardrails at boundaries | Inline validation | Centralized enforcement, easier to audit |
| Agent framework | LangChain + LangGraph | Raw API calls | Tool binding, ReAct loop, structured output |
| LLM provider | Groq (llama-3.1-8b-instant) | OpenAI, Anthropic | Free tier, fast inference, sufficient quality |
| Agent construction | Factory functions | Class hierarchy | Simpler, composable, testable |
| Sessions | In-memory dict | Redis / PostgreSQL | MVP simplicity (PostgreSQL persistence planned Phase 3) |

## Integration Points

| Service | Purpose | Auth | Rate Limits |
|---------|---------|------|-------------|
| Groq API | LLM inference | API key (`GROQ_API_KEY`) | Model-dependent RPM/TPM |
| Tavily API | Web search (Deep Agent) | API key (`TAVILY_API_KEY`) | Credit-based |

## Deployment Topology

```
docker-compose.yml
├── backend   (Dockerfile.backend)  → :8000
│   └── uvicorn src.api.main:app
└── frontend  (Dockerfile.frontend) → :3000
    └── React dev server / nginx
```

Backend and frontend are separate containers. CORS is enabled on the backend to allow cross-origin requests from the frontend.

---

*Last Updated: May 2026*
