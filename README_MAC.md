# 🍎 DFES Predictive Console - Mac Setup Guide

## 🚀 Quick Start (Recommended)

1. **Make scripts executable:**
   ```bash
   chmod +x setup_mac.sh run.sh
   ```

2. **Run setup script:**
   ```bash
   ./setup_mac.sh
   ```

3. **Start the application:**
   ```bash
   ./run.sh
   ```

4. **Open your browser:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:5000

## 📋 Manual Setup (Alternative)

### Prerequisites
- **macOS 10.15+** (Catalina or newer)
- **Terminal app** (built into macOS)

### Step 1: Install Homebrew
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Python 3.10+
```bash
brew install python@3.10
python3 --version  # Should show 3.10+
```

### Step 3: Install Node.js 18+
```bash
brew install node
node --version     # Should show 18+
npm --version      # Should show 9+
```

### Step 4: Setup Backend (Global Installation)
```bash
cd "dfes project/backend"
pip3 install -r requirements.txt
```

### Step 5: Setup Frontend
```bash
cd ../frontend
npm install
```

### Step 6: Run Application
```bash
# Terminal 1: Backend
cd "dfes project/backend"
python3 app.py

# Terminal 2: Frontend
cd "dfes project/frontend"
npm run dev
```

## 🔧 Troubleshooting

### Common Issues & Solutions

#### ❌ "Command not found: python3"
```bash
# Add Python to PATH
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

#### ❌ "Permission denied" when running scripts
```bash
chmod +x setup_mac.sh run.sh
```

#### ❌ "Port already in use"
```bash
# Find what's using the port
lsof -i :5000
lsof -i :5173

# Kill the process
kill -9 <PID>
```

#### ❌ "Module not found" errors
```bash
# Reinstall requirements globally
cd backend
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

#### ❌ "npm install" fails
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

#### ❌ "Permission denied" for pip3 install
```bash
# Install packages with user flag
pip3 install --user -r requirements.txt

# Or use sudo (not recommended but sometimes necessary)
sudo pip3 install -r requirements.txt
```

### Performance Issues

#### 🐌 Slow npm install
```bash
# Use faster package manager
npm install -g pnpm
pnpm install
```

#### 🐌 Slow Python package installation
```bash
# Use faster package manager
pip3 install --upgrade pip
pip3 install -i https://pypi.org/simple/ -r requirements.txt
```

## 📱 Alternative: Use Docker (Advanced)

If you prefer Docker:

```bash
# Install Docker Desktop for Mac first
# Then run:
docker-compose up
```

## 🌐 Access URLs

- **Frontend Dashboard**: http://localhost:5173
- **Backend Health Check**: http://localhost:5000/api/health
- **API Documentation**: http://localhost:5000/api/predictions

## 📞 Support

If you encounter issues:

1. **Check the console output** for error messages
2. **Verify all prerequisites** are installed correctly
3. **Try the troubleshooting steps** above
4. **Check file permissions** and paths

## 🎯 What You'll See

- **Interactive WA map** with region boundaries
- **Risk assessment cards** for each region
- **Resource allocation** details for DFES planning
- **Real-time weather data** integration
- **Professional dashboard** interface

## 🚨 Important Notes

- **Keep both terminals open** while running
- **Backend must start first** before frontend
- **Use Ctrl+C** to stop services gracefully
- **Check port availability** if you get connection errors
- **Python packages are installed globally** (no virtual environment needed)

## 🎉 Success Indicators

✅ Backend shows: "Running on http://0.0.0.0:5000"  
✅ Frontend shows: "Local: http://localhost:5173"  
✅ Browser opens dashboard without errors  
✅ Map loads with WA regions  
✅ Cards show risk assessments  

---

**Happy coding! 🚀**
