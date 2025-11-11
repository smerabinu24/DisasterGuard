#!/bin/bash

echo "🚀 DFES Predictive Console - Mac Setup Script"
echo "=============================================="

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "📦 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # Add Homebrew to PATH for this session
    eval "$(/opt/homebrew/bin/brew shellenv)"
else
    echo "✅ Homebrew already installed"
fi

# Check Python
if ! command -v python3 &> /dev/null || ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "🐍 Installing Python 3.10+..."
    brew install python@3.10
else
    echo "✅ Python 3.10+ already installed"
fi

# Check Node.js
if ! command -v node &> /dev/null || ! node -e "process.exit(process.version.split('v')[1].split('.')[0] < 18 ? 1 : 0)"; then
    echo "🟢 Installing Node.js 18+..."
    brew install node
else
    echo "✅ Node.js 18+ already installed"
fi

echo ""
echo "🎯 Setting up project..."

# Backend setup (global installation)
echo "🐍 Setting up Python backend (global installation)..."
cd backend
pip3 install -r requirements.txt
cd ..

# Frontend setup
echo "🟢 Setting up Node.js frontend..."
cd frontend
npm install
cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To run the application:"
echo "1. Open Terminal 1: cd 'dfes project/backend' && python3 app.py"
echo "2. Open Terminal 2: cd 'dfes project/frontend' && npm run dev"
echo ""
echo "🌐 Access the app at:"
echo "   Backend: http://localhost:5000"
echo "   Frontend: http://localhost:5173"
echo ""
echo "📱 Or use the run.sh script: ./run.sh"
