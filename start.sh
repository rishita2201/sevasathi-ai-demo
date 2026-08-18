#!/usr/bin/env bash
set -e

echo "============================================"
echo "  SevaSathi AI - One-Command Startup"
echo "============================================"

echo "[1/5] Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "  WARNING: Ollama is not installed. Install from https://ollama.com and run: ollama pull qwen2.5:7b"
else
    if ! curl -s http://localhost:11434/api/tags > /dev/null; then
        echo "  Starting Ollama..."
        (ollama serve &) 
        sleep 3
    else
        echo "  Ollama is already running."
    fi
fi

echo "[2/5] Setting up backend virtual environment..."
cd backend
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

echo "[3/5] Seeding database and ingesting knowledge base (safe to re-run)..."
python scripts/seed_db.py
python scripts/ingest_knowledge.py
python scripts/generate_sample_pdfs.py

echo "[4/5] Starting backend (FastAPI) on http://localhost:8000 ..."
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

echo "[5/5] Starting frontend (Vite) on http://localhost:5173 ..."
cd frontend
if [ ! -d "node_modules" ]; then
    npm install
fi
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "============================================"
echo "  SevaSathi AI is running!"
echo "  Backend:  http://localhost:8000/docs"
echo "  Frontend: http://localhost:5173"
echo "  Press Ctrl+C to stop both servers."
echo "============================================"

trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait
