#!/bin/bash
# scripts/start.sh
cd "/Users/adrian/Documents/dev/content factory/content source"

# 启动 API
source .venv/bin/activate
uvicorn app.api.main:app --port 8800 &
API_PID=$!

# 启动前端
cd frontend && npm run dev &
FRONTEND_PID=$!

echo "API: http://localhost:8800"
echo "Frontend: http://localhost:5173"
echo "Press Ctrl+C to stop"

trap "kill $API_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
