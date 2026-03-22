#!/bin/bash
# ============================================================
#  setup_and_run.sh — Run the Stock AI app on your computer
# ============================================================
#
#  HOW TO USE:
#  1. Open a terminal in the stock-rag folder
#  2. Run:  bash setup_and_run.sh
#
#  WHAT THIS SCRIPT DOES:
#  - Checks you have Python installed
#  - Installs all required Python packages
#  - Copies the frontend so FastAPI can serve it
#  - Starts the backend server
#
# ============================================================

echo ""
echo "╔════════════════════════════════════════╗"
echo "║   📈 Stock AI Advisor — Local Setup    ║"
echo "╚════════════════════════════════════════╝"
echo ""

# ── Step 1: Check Python ──────────────────────────────────────
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found."
    echo "   Download from: https://www.python.org/downloads/"
    echo "   (Make sure to check 'Add Python to PATH')"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo "✅ Found: $PYTHON_VERSION"

# ── Step 2: Set API Key ───────────────────────────────────────
echo ""
echo "🔑 Setting Groq API Key..."
echo "   Get yours FREE at: https://console.groq.com"
echo ""

# Check if already set in environment
if [ -z "$GROQ_API_KEY" ]; then
    echo "⚠️  GROQ_API_KEY not found in environment."
    echo "   Option 1: Set it now by editing this script"
    echo "   Option 2: Run: export GROQ_API_KEY='your-key-here'"
    echo ""
    echo "   Continuing with placeholder (will fail at runtime)..."
    export GROQ_API_KEY="PASTE_YOUR_GROQ_KEY_HERE"
else
    echo "✅ GROQ_API_KEY found in environment"
fi

# ── Step 3: Install packages ──────────────────────────────────
echo ""
echo "📦 Installing Python packages..."
echo "   (First time: ~3-5 min for PyTorch CPU download)"
echo ""

# Install PyTorch CPU-only first (much smaller than default GPU version)
pip3 install torch --index-url https://download.pytorch.org/whl/cpu -q
echo "✅ PyTorch (CPU) installed"

# Install everything else
cd backend
pip3 install -r requirements.txt -q
echo "✅ All packages installed"

# ── Step 4: Copy frontend to static folder ────────────────────
echo ""
echo "📁 Setting up frontend..."
mkdir -p static
cp -r ../frontend/. static/
echo "✅ Frontend ready"

# ── Step 5: Start the server ──────────────────────────────────
echo ""
echo "🚀 Starting server..."
echo ""
echo "════════════════════════════════════════"
echo "  🌐 Open in browser: http://localhost:8000"
echo "  📚 API docs:        http://localhost:8000/docs"
echo ""
echo "  NEXT STEPS:"
echo "  1. Go to http://localhost:8000"
echo "  2. Click 'Load Stock Data' (takes ~30 sec)"
echo "  3. Select a stock from the left sidebar"
echo "  4. Ask any question!"
echo "════════════════════════════════════════"
echo ""

# --reload = auto-restart when you edit Python files (good for development)
# --port 8000 = locally we use 8000 (not 7860 like on Spaces)
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
