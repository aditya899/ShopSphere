#!/bin/bash

# ShopSphere Demonstration Script
# Demonstrates all three agent implementations (Part A, B, C)

set -e

echo "=================================="
echo "ShopSphere Agent Demonstration"
echo "=================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Setting up virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Load environment variables
if [ -f .env ]; then
    echo "📝 Loading environment variables from .env"
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "⚠️  .env file not found. Please create one from .env.example"
    exit 1
fi

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r backend/requirements.txt

echo ""
echo "=================================="
echo "Running Part A: Basic Agent"
echo "=================================="
echo ""
echo "This demonstrates:"
echo "- 4 @tool-decorated functions"
echo "- Tool metadata inspection"
echo "- ReAct agent with 3 test queries"
echo ""

python3 -c "
import sys
sys.path.insert(0, 'backend')
from src.agents.basic_agent import test_basic_agent
test_basic_agent()
"

echo ""
echo "=================================="
echo "Running Part B: Deep Agent"
echo "=================================="
echo ""
echo "This demonstrates:"
echo "- TavilySearchResults integration"
echo "- Local-only query (order status)"
echo "- Internet-only query (trending products)"
echo "- Compound multi-tool query"
echo "- Reflection on local vs web search"
echo ""

python3 -c "
import sys
sys.path.insert(0, 'backend')
from src.agents.deep_agent import test_deep_agent, part_b_reflection
print(part_b_reflection())
"

echo ""
echo "=================================="
echo "Running Part C: Multi-Agent Orchestration"
echo "=================================="
echo ""
echo "This demonstrates:"
echo "- Product Agent (5 tools)"
echo "- Order Agent (4 tools)"
echo "- Keyword-based routing"
echo "- 5+ diverse test queries"
echo "- Reflection on specialization vs monolith"
echo ""

python3 -c "
import sys
sys.path.insert(0, 'backend')
from src.agents.multi_agent_orchestrator import test_multi_agent_orchestration, part_c_reflection
print(part_c_reflection())
"

echo ""
echo "=================================="
echo "Setup Complete! Starting API Server"
echo "=================================="
echo ""
echo "Backend API will start on: http://localhost:8000"
echo "Frontend will be available at: http://localhost:3000"
echo ""
echo "To start the full stack:"
echo "  1. Terminal 1 (Backend): python -m uvicorn src.api.main:app --reload"
echo "  2. Terminal 2 (Frontend): cd frontend && npm install && npm start"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""

# Optionally start the API server
read -p "Start API server now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cd backend
    python3 -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
fi
