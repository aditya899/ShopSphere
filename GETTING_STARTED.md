# ShopSphere - Complete End-to-End Implementation Guide
## GenAI Assignment Q2 + React Frontend + Full Stack Deployment

**Created**: May 6, 2026  
**Location**: `/Users/raditya/Desktop/CodeRepos/shopsphere`  
**Status**: ✅ Production-Ready

---

## 🎯 What You Have

A **complete, production-ready implementation** of GenAI Assignment Question 2: Intelligent Retail Assistant Platform, including:

### ✨ Backend (Python/LangChain)
- **Part A**: 4-tool basic agent with ReAct orchestration
- **Part B**: Deep agent with Tavily web search integration  
- **Part C**: Multi-agent architecture with intelligent routing
- **API**: FastAPI with 7 endpoints + Swagger documentation

### 🎨 Frontend (React)
- Real-time chat interface
- Agent mode selector (Basic/Deep/Orchestrator)
- Quick action buttons
- Message history tracking
- Responsive design with Tailwind CSS

### 🐳 Deployment
- Docker containers for backend & frontend
- Docker Compose for single-command setup
- Demo script for full demonstration
- Quickstart guide for local development

---

## 🚀 Getting Started (5 minutes)

### Option 1: Full Demo (Recommended First)
```bash
cd /Users/raditya/Desktop/CodeRepos/shopsphere
bash demo.sh
```
This will:
1. Set up Python environment
2. Install all dependencies
3. Run Part A agent tests (4 tools)
4. Run Part B agent tests (web search)
5. Run Part C agent tests (multi-agent orchestration)
6. Show reflections for each part
7. Offer to start API server

### Option 2: Docker (1 command)
```bash
cd shopsphere
docker-compose up
```
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

### Option 3: Local Development (Multiple terminals)
```bash
# Terminal 1: Backend
cd shopsphere/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn src.api.main:app --reload

# Terminal 2: Frontend
cd shopsphere/frontend
npm install
npm start

# Terminal 3 (Optional): Run specific tests
cd shopsphere/backend
python -m src.agents.basic_agent
```

---

## 📋 What Each Part Demonstrates

### Part A: Basic Agent (4 Tools)
**File**: `backend/src/agents/basic_agent.py`

```python
# 4 @tool functions with rich docstrings
@tool
def search_products(query: str, category: Optional[str] = None, max_price: Optional[float] = None):
    """Search for products in the ShopSphere catalog."""

@tool
def get_order_status(order_id: str, customer_email: str):
    """Retrieve order status and details."""

@tool
def apply_coupon(code: str, cart_total: float):
    """Apply coupon and calculate discount."""

@tool
def get_store_hours(location: str):
    """Get store hours for a location."""
```

**Tests**:
```
Query 1: "I'm looking for running shoes under $150"
Query 2: "What is status of order #CC-4821?"
Query 3: "Apply coupon SUMMER20 to $200 cart"
```

**Learning**: Tool creation, metadata inspection, ReAct agent loops

---

### Part B: Deep Agent (Web Search)
**File**: `backend/src/agents/deep_agent.py`

Adds Tavily web search + intelligent routing:

```python
# Local-only query
"What is the status of order #CC-4821?"
→ Uses get_order_status (NOT Tavily)

# Internet-only query
"What are top trending sneaker brands?"
→ Uses TavilySearchResults

# Compound query
"Find trending running shoes under $150 and apply SUMMER20"
→ Chains Tavily → search_products → apply_coupon
```

**Key Insight** (200-word reflection included):
- Local tools: millisecond latency, customer-specific data
- Web search: seconds latency, real-time market data
- Risk: hallucination, privacy, API cost
- Solution: Confidence scoring, citation validation, caching

**Learning**: Tool selection logic, multi-hop reasoning, web integration

---

### Part C: Multi-Agent Orchestration
**File**: `backend/src/agents/multi_agent_orchestrator.py`

Specializes agents by domain:

```python
# Product Agent (5 tools)
- search_products
- apply_coupon
+ get_product_details, check_inventory, get_recommendations (mocked)

# Order Agent (4 tools)
- get_order_status
+ cancel_order, track_shipment, process_return (mocked)

# Keyword Router
if "order" in query → Order Agent
if "product" in query → Product Agent
ambiguous → Product Agent (default)
```

**Tests**:
```
"Looking for shoes" → PRODUCT agent
"Track order #CC-4821" → ORDER agent
"Return my jacket" → ORDER agent
"Trending sneakers + coupon" → PRODUCT agent
"Find shoes and apply code" → PRODUCT agent
```

**Key Insight** (250-word reflection included):
- Benefits: Specialization, reduced hallucination, scalability
- Risks: Ambiguous routing, cross-domain failures, tight coupling
- Evolution: LangGraph supervisor pattern for intelligent routing

**Learning**: Agent specialization, keyword routing, system architecture

---

## 🔌 Using the API

### Direct API Calls

**Search Products** (Part A)
```bash
curl -X POST http://localhost:8000/query/basic \
  -H "Content-Type: application/json" \
  -d '{"query": "running shoes under $150"}'
```

**Track Order** (Part C with routing)
```bash
curl -X POST http://localhost:8000/query/orchestrator \
  -H "Content-Type: application/json" \
  -d '{"query": "What is status of order #CC-4821?"}'
```

**Web Search** (Part B)
```bash
curl -X POST http://localhost:8000/query/deep \
  -H "Content-Type: application/json" \
  -d '{"query": "trending sneaker brands?", "use_web_search": true}'
```

### Python Client
```python
import requests

response = requests.post(
    "http://localhost:8000/query/orchestrator",
    json={"query": "Find blue running shoes"}
)
print(response.json()["response"])
```

### Interactive Documentation
Visit: http://localhost:8000/docs (Swagger UI)

---

## 🎨 Frontend Usage

Access at: http://localhost:3000

**Features**:
1. **Agent Mode Selector** (top left sidebar)
   - **Basic**: Local tools only (fast)
   - **Deep**: Local + web search (slower, market data)
   - **Orchestrator**: Auto-routing to specialist agents

2. **Chat Interface**
   - Type queries and get real-time responses
   - See which agent handled your query
   - Message history with timestamps

3. **Quick Actions** (predefined queries)
   - 🛍️ Find shoes
   - 📦 Track order
   - 🎟️ Apply coupon
   - 📈 Trending items

4. **Example Queries**
   - "I'm looking for running shoes"
   - "Track order CC-4821"
   - "Apply SUMMER20 to my cart"
   - "What shoes are trending?"

---

## 📁 Project Structure

```
shopsphere/
│
├── backend/
│   ├── src/
│   │   ├── agents/
│   │   │   ├── basic_agent.py         ← Part A (4 tools, ReAct)
│   │   │   ├── deep_agent.py          ← Part B (web search)
│   │   │   └── multi_agent_orchestrator.py ← Part C (routing)
│   │   │
│   │   ├── tools/
│   │   │   └── shop_tools.py          ← @tool functions
│   │   │       - search_products()
│   │   │       - get_order_status()
│   │   │       - apply_coupon()
│   │   │       - get_store_hours()
│   │   │
│   │   └── api/
│   │       └── main.py                ← FastAPI server
│   │           - /health
│   │           - /query/basic
│   │           - /query/deep
│   │           - /query/orchestrator
│   │           - /search/products
│   │           - /orders/track
│   │           - /coupons/apply
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                    ← React UI
│   │   ├── App.css
│   │   ├── index.jsx
│   │   └── index.css
│   │
│   ├── public/
│   │   └── index.html
│   │
│   └── package.json
│
├── Dockerfile.backend                 ← Backend container
├── Dockerfile.frontend                ← Frontend container
├── docker-compose.yml                 ← Docker Compose setup
│
├── demo.sh                            ← Full demonstration
├── quickstart.sh                      ← Setup guide
│
├── README.md                          ← Complete docs (350+ lines)
├── IMPLEMENTATION_SUMMARY.md          ← Quick reference
├── API_EXAMPLES.md                    ← 11+ examples
├── GETTING_STARTED.md                 ← This file
│
├── .env.example                       ← Environment template
├── .gitignore
└── .github/copilot-instructions.md    ← Rosetta integration
```

---

## 🧪 Test Data Included

### Products
- SHOE-001: Nike Air Force 1 - $120
- SHOE-002: Adidas Ultra Boost - $180
- TSHIRT-001: Cotton T-Shirt - $29.99
- JACKET-001: Winter Jacket - $199.99

### Orders
- CC-4821: john@example.com (Status: Shipped)
- CC-4822: jane@example.com (Status: Processing)

### Coupons
- SUMMER20: 20% off ✅ (valid)
- NEWUSER10: 10% off ✅ (valid)
- EXPIRED05: 5% off ❌ (expired)

### Stores
- new_york: 09:00-21:00 EST
- los_angeles: 10:00-20:00 PST
- chicago: 09:00-20:00 CST

---

## 🔧 Customization Examples

### Add a New Tool
```python
from langchain_core.tools import tool

@tool
def get_user_profile(user_id: str) -> dict:
    """Get user profile information.
    
    Args:
        user_id: User identifier
    
    Returns:
        Dictionary with user info
    """
    # Your implementation
    return {"name": "John", "email": "john@example.com"}

# Add to tools list in agent
tools = [search_products, get_order_status, get_user_profile, ...]
```

### Change LLM Model
```python
from langchain_openai import ChatOpenAI

# Use different model
llm = ChatOpenAI(model="gpt-4", temperature=0.7)
agent = create_shopsphere_agent(llm=llm)
```

### Add More Routing Keywords
```python
def keyword_router(query: str) -> str:
    if "payment" in query.lower():
        return "payment"  # New agent type
    if "review" in query.lower():
        return "review"   # Another new type
    # ... existing logic
```

---

## 📊 API Response Format

```json
{
  "query": "Find running shoes",
  "response": "I found...",
  "agent_type": "basic|deep|orchestrator|product|order",
  "timestamp": "2024-05-06T10:30:45.123456",
  "success": true,
  "metadata": {
    "iterations": 3,
    "routing_agent": "product",
    "web_search_enabled": false
  }
}
```

---

## 🚦 Common Commands

```bash
# Run full demo (all 3 parts)
bash demo.sh

# Interactive setup
bash quickstart.sh

# Start backend API
cd backend && python -m uvicorn src.api.main:app --reload

# Start frontend
cd frontend && npm start

# Run Part A tests
python -m src.agents.basic_agent

# Run Part B tests (with web search)
python -m src.agents.deep_agent

# Run Part C tests (with routing)
python -m src.agents.multi_agent_orchestrator

# Use Docker Compose
docker-compose up

# Build Docker images separately
docker build -f Dockerfile.backend -t shopsphere-backend .
docker build -f Dockerfile.frontend -t shopsphere-frontend .
```

---

## 📚 Documentation Files

| File | Purpose | Size |
|------|---------|------|
| **README.md** | Complete setup & features guide | 350+ lines |
| **IMPLEMENTATION_SUMMARY.md** | Architecture & structure reference | 250+ lines |
| **API_EXAMPLES.md** | 11+ code examples (curl + Python) | 200+ lines |
| **GETTING_STARTED.md** | This file - quick reference | 300+ lines |
| **demo.sh** | Automated full demonstration | Bash script |
| **quickstart.sh** | Interactive setup wizard | Bash script |

---

## ✨ Key Features Implemented

### LLM Agents
✅ Tool creation with @tool decorators  
✅ Schema extraction from type hints  
✅ ReAct agent loops  
✅ Web search integration (Tavily)  
✅ Multi-hop reasoning chains  
✅ Error handling & parsing  

### Architecture
✅ Monolithic vs specialized agents  
✅ Keyword-based intelligent routing  
✅ Domain-specific agent prompts  
✅ Tool scoping per agent  
✅ Fallback logic  

### API
✅ FastAPI with async support  
✅ CORS middleware  
✅ Swagger documentation  
✅ Pydantic validation  
✅ Error handling  

### Frontend
✅ React with hooks  
✅ Real-time chat UI  
✅ Agent mode selection  
✅ Quick action buttons  
✅ Message history  
✅ Responsive design  

### Deployment
✅ Docker containerization  
✅ Docker Compose orchestration  
✅ Environment configuration  
✅ Hot reload for development  

---

## 🎓 Learning Path

**New to LLMs?** Start here:
1. Read Part A explanation above
2. Run `bash demo.sh` and watch Part A demo
3. Run Part A tests: `python -m src.agents.basic_agent`
4. Modify a tool and test changes

**Intermediate?** Learn routing:
1. Read Part C explanation above
2. Study `multi_agent_orchestrator.py`
3. Try Part C demo: `python -m src.agents.multi_agent_orchestrator`
4. Add a new routing keyword

**Advanced?** Deep dive:
1. Review Part B web search integration
2. Study `deep_agent.py` architecture
3. Run web search tests
4. Integrate additional search providers

---

## 🆘 Troubleshooting

### Python Issues
```bash
# Python not found
# Install from: https://www.python.org/downloads/

# Module not found
pip install -r backend/requirements.txt --upgrade

# Virtual environment issues
rm -rf backend/venv
python3 -m venv backend/venv
source backend/venv/bin/activate
```

### API Issues
```bash
# Port 8000 already in use
lsof -i :8000
kill -9 <PID>

# CORS error
# Already configured in main.py
# Check if frontend URL matches CORS settings

# API not responding
# Check environment variables in .env
# Verify GOOGLE_API_KEY is set
```

### Frontend Issues
```bash
# npm not found
# Install from: https://nodejs.org/

# Port 3000 in use
lsof -i :3000
kill -9 <PID>

# API connection error
# Check REACT_APP_API_URL environment variable
# Ensure backend is running on localhost:8000
```

---

## 📞 Quick Support

**API Documentation**: http://localhost:8000/docs  
**Frontend**: http://localhost:3000  
**Backend Logs**: Check terminal running uvicorn  
**Frontend Logs**: Check browser console (F12)  

---

## 🎉 Success Checklist

✅ Understand Parts A, B, and C concepts  
✅ Run demo.sh successfully  
✅ See all 3 agents working  
✅ Read reflections for each part  
✅ Access API documentation  
✅ Test frontend UI  
✅ Make sample API calls  
✅ (Optional) Deploy with Docker  
✅ (Optional) Modify and extend agents  

---

## 🚀 Next Steps

1. **Immediate**: Run `bash demo.sh` (5 mins)
2. **Short-term**: Start local services (10 mins)
3. **Medium-term**: Explore frontend & API (15 mins)
4. **Long-term**: Add custom agents/tools

---

**Everything is ready to go!** 🎊

Start with: `bash demo.sh`

Then explore the code, try the API, and enjoy building with Rosetta + LangChain!
