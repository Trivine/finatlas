#!/bin/bash
set -e

# Script to run FinAtlas locally
# This script starts both backend and frontend servers

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo "🚀 Starting FinAtlas locally..."
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
    exit
}
trap cleanup SIGINT SIGTERM

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Warning: Ollama doesn't appear to be running"
    echo "   Start Ollama with: ollama serve"
    echo "   Then pull a model with: ollama pull llama2"
    echo ""
fi

# Start Backend
echo "🔧 Starting backend server..."
cd "$BACKEND_DIR"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing backend dependencies..."
    pip install -q -r requirements.txt
fi

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
    else
        cat > .env << EOF
OLLAMA_MODEL=llama2
OLLAMA_BASE_URL=http://localhost:11434
CHROMA_DB_PATH=./chroma_db
SECRET_KEY=dev-secret-key-change-in-production
EOF
    fi
fi

echo "   Backend will run on http://localhost:8000"
python main.py &
BACKEND_PID=$!
echo "   ✅ Backend started (PID: $BACKEND_PID)"
echo ""

# Wait a bit for backend to start
sleep 3

# Start Frontend
echo "🎨 Starting frontend server..."
cd "$FRONTEND_DIR"

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

# Ensure .env file exists for frontend (Vite uses VITE_API_URL)
if [ ! -f ".env.local" ]; then
    echo "VITE_API_URL=http://localhost:8000" > .env.local
fi

echo "   Frontend will run on http://localhost:3000"
npm run dev &
FRONTEND_PID=$!
echo "   ✅ Frontend started (PID: $FRONTEND_PID)"
echo ""

echo "✅ FinAtlas is running!"
echo ""
echo "📋 Access URLs:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for both processes
wait

