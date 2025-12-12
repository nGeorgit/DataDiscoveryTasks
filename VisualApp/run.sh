#!/bin/bash

# Activate virtual environment
source ../venv/bin/activate

# Start Backend in background
echo "Starting Backend on port 8000..."
cd backend
python -m uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Start Frontend
echo "Starting Frontend..."
cd ../frontend
npm install # Ensure dependencies are installed (fast if already done)
npm run dev -- --open &
FRONTEND_PID=$!

# Cleanup function
cleanup() {
    echo "Stopping servers..."
    kill $BACKEND_PID
    kill $FRONTEND_PID
    exit
}

# Trap SIGINT (Ctrl+C)
trap cleanup SIGINT

# Wait for processes
wait $BACKEND_PID $FRONTEND_PID
