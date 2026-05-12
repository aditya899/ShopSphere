---
title: ShopSphere - Intelligent Retail Assistant Platform
description: End-to-end GenAI Assignment Q2 implementation with agents, tools, and React frontend
applyTo:
  - .
---

# ShopSphere - Rosetta Initialized Project

This is a complete implementation of GenAI Assignment Question 2: **Intelligent Retail Assistant Platform**.

## What is ShopSphere?

ShopSphere is a production-ready intelligent retail assistant powered by LangChain agents and Rosetta MCP for context management.

### Three-Part Implementation

**Part A: Basic Agent (4 Tools)**
- `search_products` - Product catalog search
- `get_order_status` - Order tracking
- `apply_coupon` - Discount application
- `get_store_hours` - Store information
- ReAct agent orchestration with error handling
- Tool metadata inspection

**Part B: Deep Agent (Web Search)**
- Integrates Tavily web search
- Intelligent local vs internet tool selection
- Multi-hop reasoning chains
- Handles compound queries (web + local tools)

**Part C: Multi-Agent Orchestration**
- Product Agent (specialized for shopping)
- Order Agent (specialized for orders)
- Intelligent keyword-based routing
- Domain separation for scalability

### Frontend & Backend

- **React Frontend**: Real-time chat interface with agent mode selection
- **FastAPI Backend**: REST API with Swagger documentation
- **Docker Deployment**: Complete containerization setup

---

## Quick Commands

### Run Full Demo (All 3 Parts)
```bash
bash demo.sh
```

### Start Local Development
```bash
# Backend
cd backend && python -m uvicorn src.api.main:app --reload

# Frontend (in another terminal)
cd frontend && npm start
```

### Run Specific Agent Tests
```bash
# Part A - Basic Agent
python -m src.agents.basic_agent

# Part B - Deep Agent (with web search)
python -m src.agents.deep_agent

# Part C - Multi-Agent Orchestrator
python -m src.agents.multi_agent_orchestrator
```

### Docker Deployment
```bash
docker-compose up
```

---

## Project Structure

```
shopsphere/
├── backend/src/
│   ├── agents/
│   │   ├── basic_agent.py          (Part A - 4 tools)
│   │   ├── deep_agent.py           (Part B - Web search)
│   │   └── multi_agent_orchestrator.py (Part C - Routing)
│   ├── tools/
│   │   └── shop_tools.py           (@tool functions)
│   └── api/
│       └── main.py                 (FastAPI endpoints)
├── frontend/src/
│   ├── App.jsx                     (React UI)
│   └── index.jsx
├── docker-compose.yml
└── demo.sh
```

---

## Key Features

✅ **Complete LLM Agent Implementation**
- Tool creation with @tool decorators
- Schema extraction from type hints
- ReAct agent loops with error handling
- Web search integration via Tavily

✅ **Production-Ready**
- Error handling and logging
- API documentation with Swagger
- Docker containerization
- Environment configuration

✅ **Frontend Integration**
- Real-time chat interface
- Agent mode selector
- Quick action buttons
- Message history tracking

✅ **Scalability Patterns**
- Specialized agent architecture
- Keyword-based intelligent routing
- Domain separation
- Tool scoping per agent

---

## Important Files

| File | Purpose |
|------|---------|
| `README.md` | Complete documentation and setup guide |
| `IMPLEMENTATION_SUMMARY.md` | Quick reference and structure |
| `API_EXAMPLES.md` | 11+ curl and Python examples |
| `demo.sh` | Run full demonstration |
| `quickstart.sh` | Interactive setup guide |

---

## Using with Rosetta

This project is set up for Rosetta MCP integration. Use these commands:

### List Skills
```
Rosetta, list available skills for retail agent development
```

### Get Workflow Guidance
```
Rosetta, show best practices for multi-agent orchestration
```

### Context Management
```
Rosetta, I need to add a new agent type to ShopSphere
```

---

## API Endpoints

Base URL: `http://localhost:8000`

```
GET  /health                          - Health check
POST /query/basic                      - Part A (basic agent)
POST /query/deep                       - Part B (deep agent + web)
POST /query/orchestrator               - Part C (auto-routing)
POST /search/products                  - Direct product search
POST /orders/track                     - Direct order tracking
POST /coupons/apply                    - Direct coupon application
```

Interactive API docs: `http://localhost:8000/docs`

---

## Test Data

### Sample Products
- SHOE-001: Nike Air Force 1 ($120)
- SHOE-002: Adidas Ultra Boost ($180)
- TSHIRT-001: Cotton T-Shirt ($29.99)
- JACKET-001: Winter Jacket ($199.99)

### Sample Orders
- CC-4821: john@example.com (Shipped)
- CC-4822: jane@example.com (Processing)

### Sample Coupons
- SUMMER20: 20% off (valid)
- NEWUSER10: 10% off (valid)

---

## Implementation Timeline

- **Part A**: Basic agent with 4 tools + ReAct orchestration
- **Part B**: Deep agent with Tavily web search integration
- **Part C**: Multi-agent with intelligent routing
- **Frontend**: React UI with chat interface
- **Backend**: FastAPI REST API wrapper
- **Deployment**: Docker & Docker Compose

---

## Getting Help

1. **API Issues**: Check `http://localhost:8000/docs` (Swagger UI)
2. **Code Examples**: See `API_EXAMPLES.md`
3. **Setup Help**: Run `bash quickstart.sh`
4. **Complete Guide**: Read `README.md`

---

## Next Steps

1. Clone: `cd shopsphere`
2. Setup: `bash quickstart.sh`
3. Demo: `bash demo.sh`
4. Develop: Modify agents/tools as needed
5. Deploy: `docker-compose up`

---

**Status**: ✅ Production-Ready  
**Last Updated**: May 6, 2026  
**Implementation**: Complete with all 3 parts  
**Frontend**: React with Tailwind CSS  
**Deployment**: Docker Compose ready
