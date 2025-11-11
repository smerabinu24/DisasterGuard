#!/bin/bash

echo "🚀 Starting DFES Predictive Console..."
echo "====================================="

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "❌ Port $1 is already in use. Please stop the service using port $1 first."
        exit 1
    fi
}

# Check if ports are available
check_port 5000
check_port 5173

echo "✅ Ports available"
echo ""

# Start backend (global Python installation)
echo "🐍 Starting Python backend..."
cd backend
echo "   Backend starting on http://localhost:5000"
echo "   Press Ctrl+C to stop backend"
echo ""
python3 app.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend
echo "🟢 Starting React frontend..."
cd ../frontend
echo "   Frontend starting on http://localhost:5173"
echo "   Press Ctrl+C to stop frontend"
echo ""
npm run dev &
FRONTEND_PID=$!

echo ""
echo "🎉 Both services are starting..."
echo "   Backend: http://localhost:5000"
echo "   Frontend: http://localhost:5173"
echo ""
echo "📱 Press Ctrl+C to stop both services"
echo ""

# Wait for user to stop
trap "echo ''; echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '✅ Services stopped'; exit" INT

# Keep script running
wait
