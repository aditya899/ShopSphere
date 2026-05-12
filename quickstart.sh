#!/bin/bash
# Quick Start Guide for ShopSphere

echo "================================"
echo "ShopSphere Quick Start"
echo "================================"
echo ""

# Function to check if command exists
command_exists () {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

if ! command_exists node; then
    echo "⚠️  Node.js not found. Frontend features will be unavailable."
    echo "   Install from: https://nodejs.org/"
fi

echo "✅ Python: $(python3 --version)"
[[ -n "$(command -v node)" ]] && echo "✅ Node.js: $(node --version)" || true

echo ""
echo "================================"
echo "Step 1: Environment Setup"
echo "================================"

if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys"
    echo ""
    echo "   1. Get GOOGLE_API_KEY from: https://makersuite.google.com/app/apikey"
    echo "   2. Get TAVILY_API_KEY from: https://tavily.com/"
    echo ""
    read -p "Press Enter after updating .env..."
fi

echo ""
echo "================================"
echo "Step 2: Backend Setup"
echo "================================"

cd backend
python3 -m venv venv
source venv/bin/activate

pip install --quiet -r requirements.txt

echo "✅ Backend dependencies installed"

cd ..

echo ""
echo "================================"
echo "Step 3: Frontend Setup"
echo "================================"

if command_exists node; then
    cd frontend
    npm install --silent
    echo "✅ Frontend dependencies installed"
    cd ..
fi

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "To start the services:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python -m uvicorn src.api.main:app --reload"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm start"
echo ""
echo "Terminal 3 (Run Tests/Demo):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python -m src.agents.basic_agent"
echo ""
echo "API Docs: http://localhost:8000/docs"
echo "Frontend:  http://localhost:3000"
echo ""
