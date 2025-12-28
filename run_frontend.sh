#!/bin/bash
# Frontend Server Startup Script

cd "$(dirname "$0")/frontend"
echo "Starting KJ-QMT Frontend Server..."
echo "Frontend will be available at: http://localhost:5173"
echo ""
npm run dev

