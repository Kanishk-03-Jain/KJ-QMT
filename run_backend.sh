#!/bin/bash
# Backend Server Startup Script

cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "Starting KJ-QMT Backend Server..."
echo "Server will be available at: http://127.0.0.1:8000"
echo ""
uvicorn api_server.api_main:app --reload --host 127.0.0.1 --port 8000

