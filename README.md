# ShopSphere - End-to-End Implementation
## GenAI Assignment Question 2: Intelligent Retail Assistant Platform

### 📋 Overview

ShopSphere is a complete implementation of GenAI Assignment Question 2, featuring:

- **Part A**: Basic agent with 4 @tool functions and ReAct orchestration
- **Part B**: Deep agent with Tavily web search integration  
- **Part C**: Multi-agent architecture with intelligent routing
- **Frontend**: React-based conversational UI
- **Backend**: FastAPI REST API with LangChain agents
- **Deployment**: Docker Compose for local development

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 16+
- Docker & Docker Compose (optional)
- Google Generative AI API Key
- Tavily API Key (for Part B web search)

### Local Development Setup

**1. Clone and Install**
```bash
cd shopsphere

# Backend setup
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

**2. Environment Configuration**
```bash
# Create .env file in project root
GOOGLE_API_KEY=your_google_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**3. Run Demo Script**
```bash
bash demo.sh
```

This runs all three agent demonstrations and shows the API in action.

**4. Start Services**

Terminal 1 (Backend):
```bash
cd backend
python -m uvicorn src.api.main:app --reload
# Available at: http://localhost:8000
```

Terminal 2 (Frontend):
```bash
cd frontend
npm start
# Available at: http://localhost:3000
```

---

## 📚 Implementation Details

### Part A: Basic Agent (4 Tools)

**Location**: `backend/src/agents/basic_agent.py`

Tools:
- `search_products(query, category, max_price)` - Search product catalog
- `get_order_status(order_id, customer_email)` - Track orders
- `apply_coupon(code, cart_total)` - Apply discount codes
- `get_store_hours(location)` - Check store hours

**Features**:
- Tool metadata inspection (programmatic schema extraction)
- ReAct agent with max_iterations=5
- Handles parsing errors gracefully
- Test queries for validation

**Run**: 
```bash
cd backend
python -m src.agents.basic_agent
```

### Part B: Deep Agent (With Web Search)

**Location**: `backend/src/agents/deep_agent.py`

Added:
- `TavilySearchResults` - Real-time web search tool
- Multi-hop reasoning (chain local + web tools)
- Local-only, internet-only, and compound query handling

**Test Scenarios**:
1. **Local Only**: Order status (use get_order_status)
2. **Internet Only**: Trending sneakers (use Tavily)
3. **Compound**: Trending shoes under $150 + coupon (chain multiple tools)

**Key Insight** (Part B.5 Reflection):
- Local tools: ms latency, customer-specific data
- Web search: seconds latency, dynamic market data
- Risk: hallucination, privacy, cost
- Solution: Confidence scoring, citation validation, caching

**Run**:
```bash
cd backend
python -m src.agents.deep_agent
```

### Part C: Multi-Agent Orchestration

**Location**: `backend/src/agents/multi_agent_orchestrator.py`

Architecture:
```
User Query
    ↓
[Keyword Router]
    ↓
  ├─ Product Agent (5 tools)
  │  ├─ search_products
  │  ├─ apply_coupon
  │  └─ [get_product_details, check_inventory, get_recommendations - mocked]
  │
  └─ Order Agent (4 tools)
     ├─ get_order_status
     └─ [cancel_order, track_shipment, process_return - mocked]
```

**Routing Logic**:
- Order keywords: "order", "tracking", "cancel", "return", "shipment"
- Product keywords: "search", "product", "price", "coupon", "recommend"
- Ambiguous: default to Product Agent

**Run**:
```bash
cd backend
python -m src.agents.multi_agent_orchestrator
```

---

## 🔌 API Endpoints

Base URL: `http://localhost:8000`

### Core Endpoints

**Health Check**
```bash
GET /health
```

**Query Endpoints**
```bash
# Part A - Basic Agent
POST /query/basic
Body: { "query": "Search for running shoes" }

# Part B - Deep Agent (with web search)
POST /query/deep
Body: { "query": "What are trending sneakers?", "use_web_search": true }

# Part C - Multi-Agent Orchestrator
POST /query/orchestrator
Body: { "query": "Track my order #CC-4821" }
```

**Specialized Endpoints**
```bash
# Product search
POST /search/products?query=shoes&category=shoes&max_price=150

# Order tracking
POST /orders/track?order_id=CC-4821&email=john@example.com

# Coupon application
POST /coupons/apply?code=SUMMER20&cart_total=200
```

### API Documentation
Interactive Swagger UI: `http://localhost:8000/docs`

---

## 🎨 Frontend Features

**Location**: `frontend/src/App.jsx`

Features:
- Real-time chat interface
- Agent mode selector (Basic / Deep / Orchestrator)
- Quick action buttons
- Agent type display
- Message history
- Loading states
- Error handling

**Agent Mode Toggle**:
- **Basic**: Local tools only (fast, no web)
- **Deep**: Local + web search (slower, market data)
- **Orchestrator**: Auto-routing to specialized agents

---

## 🐳 Docker Deployment

**Quick Start with Docker Compose**:
```bash
docker-compose up
```

This starts:
- Backend API on port 8000
- Frontend on port 3000

**Individual Services**:
```bash
# Backend only
docker build -f Dockerfile.backend -t shopsphere-backend .
docker run -p 8000:8000 -e GOOGLE_API_KEY=xxx shopsphere-backend

# Frontend only
docker build -f Dockerfile.frontend -t shopsphere-frontend .
docker run -p 3000:3000 shopsphere-frontend
```

---

## 📊 Test Cases & Demonstrations

### Part A Test Cases (Basic Agent)
```python
1. "I'm looking for running shoes under $150"
   → Uses: search_products

2. "What is the status of order #CC-4821? My email is john@example.com"
   → Uses: get_order_status

3. "Can I apply coupon SUMMER20 to a $200 cart?"
   → Uses: apply_coupon
```

### Part B Test Cases (Deep Agent)
```python
1. [Local] "What is the status of order #CC-4821?"
   → Uses: get_order_status (NOT Tavily)

2. [Internet] "What are the top trending sneaker brands right now?"
   → Uses: TavilySearchResults

3. [Compound] "Find trending running shoes under $150 and apply SUMMER20"
   → Uses: Tavily → search_products → apply_coupon
```

### Part C Test Cases (Multi-Agent)
```python
1. "I'm looking for running shoes" → PRODUCT agent
2. "What is the status of order #CC-4821?" → ORDER agent
3. "I want to return my jacket" → ORDER agent
4. "Check inventory for blue jacket" → PRODUCT agent
5. "Find trending sneakers and apply coupon" → PRODUCT agent
```

---

## 🧬 Rosetta Integration

This project is initialized with Rosetta MCP for context management.

**Rosetta MCP Configuration** (`.vscode/mcp.json`):
```json
{
  "servers": {
    "Rosetta": {
      "url": "https://rosetta.evergreen.gcp.griddynamics.net/mcp"
    }
  }
}
```

**Rosetta Benefits for ShopSphere**:
1. **Context Management**: Rules, skills, workflows for agents
2. **Versioning**: Prompt versioning and A/B testing
3. **Guardrails**: Safety constraints for agent behavior
4. **Cross-project Intelligence**: Share best practices across teams

---

## 📁 Project Structure

```
shopsphere/
├── backend/
│   ├── src/
│   │   ├── agents/
│   │   │   ├── basic_agent.py        (Part A)
│   │   │   ├── deep_agent.py         (Part B)
│   │   │   └── multi_agent_orchestrator.py  (Part C)
│   │   ├── tools/
│   │   │   └── shop_tools.py         (4 @tool functions)
│   │   └── api/
│   │       └── main.py               (FastAPI wrapper)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx                   (React UI)
│   │   ├── App.css
│   │   └── index.jsx
│   ├── public/
│   │   └── index.html
│   └── package.json
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
└── demo.sh                           (Full demonstration)
```

---

## 🔑 Key Learnings

### Part A: Tool Engineering
- @tool decorators for LangChain integration
- Schema extraction from type hints
- ReAct agent orchestration
- Error handling in agent loops

### Part B: Agent Capabilities Expansion
- Web search integration via Tavily
- Local vs remote tool selection
- Multi-hop reasoning chains
- Hallucination risk management

### Part C: System Architecture
- Agent specialization vs monolithic design
- Keyword-based routing
- Domain separation patterns
- Scaling considerations

---

## 🚦 Running the Full Demo

```bash
# 1. Enter directory
cd shopsphere

# 2. Run demo script (sets up and shows all 3 parts)
bash demo.sh

# 3. Follow prompts to start API server

# 4. In another terminal, start frontend
cd frontend
npm install
npm start

# 5. Open http://localhost:3000 in browser

# 6. Try different agent modes and queries
```

---

## 🔧 Customization

### Adding More Tools
```python
from langchain_core.tools import tool

@tool
def new_tool(param1: str) -> str:
    """Full docstring with Args/Returns"""
    # Implementation
    return result
```

### Changing Agent Models
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4", temperature=0)
agent = create_shopsphere_agent(llm=llm)
```

### Adjusting Router Logic
```python
def keyword_router(query: str) -> str:
    # Add custom keywords
    if "payment" in query.lower():
        return "payment"
    # ... more logic
```

---

## 📞 Support & Troubleshooting

**API not responding**:
```bash
# Check if port 8000 is available
lsof -i :8000

# Verify dependencies
pip install --upgrade langchain
```

**Frontend can't reach backend**:
```bash
# Set REACT_APP_API_URL environment variable
export REACT_APP_API_URL=http://localhost:8000
npm start
```

**Missing API keys**:
```bash
# Ensure .env file exists with:
GOOGLE_API_KEY=your_key
TAVILY_API_KEY=your_key
```

---

## 📝 References

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Guide](https://python.langchain.com/docs/langgraph)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Tavily Search API](https://tavily.com/)

---

**Created**: May 6, 2026  
**Implementation**: Complete end-to-end ShopSphere with Rosetta MCP  
**Status**: Production-ready for demonstration
