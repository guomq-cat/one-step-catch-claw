#!/bin/bash
# One-Step Catch Claw - Web Version with Analytics Quick Launcher

echo "======================================================"
echo "  One-Step Catch Claw - Web Interface + Analytics"
echo "======================================================"
echo ""

# Check if Python is available
if command -v python3 &> /dev/null; then
    PYTHON_EXEC="python3"
elif command -v python &> /dev/null; then
    PYTHON_EXEC="python"
else
    echo "❌ Error: Python not found. Please install Python 3.8+"
    exit 1
fi

echo "✓ Found Python: $PYTHON_EXEC"
$PYTHON_EXEC --version
echo ""

# Check if required packages are installed
MISSING_DEPS=""

if ! $PYTHON_EXEC -c "import flask" 2>/dev/null; then
    MISSING_DEPS="$MISSING_DEPS flask"
fi

if ! $PYTHON_EXEC -c "import flask_socketio" 2>/dev/null; then
    MISSING_DEPS="$MISSING_DEPS flask-socketio"
fi

if ! $PYTHON_EXEC -c "import user_agents" 2>/dev/null; then
    MISSING_DEPS="$MISSING_DEPS user-agents"
fi

if [ -n "$MISSING_DEPS" ]; then
    echo "⚠️  Missing dependencies:$MISSING_DEPS"
    echo ""
    
    if [ -f "requirements-web.txt" ]; then
        echo "Installing dependencies from requirements-web.txt..."
        $PYTHON_EXEC -m pip install -r requirements-web.txt
    else
        echo "Installing missing packages..."
        $PYTHON_EXEC -m pip install flask flask-socketio eventlet user-agents
    fi
    
    if [ $? -ne 0 ]; then
        echo ""
        echo "❌ Failed to install dependencies"
        exit 1
    fi
    echo ""
    echo "✓ Dependencies installed successfully"
    echo ""
fi

echo "✓ All dependencies installed"
echo ""
echo "======================================================"
echo "  Starting Web Server with Analytics"
echo "======================================================"
echo ""
echo "🌐 Main Interface:  http://localhost:5000"
echo "📊 Admin Dashboard: http://localhost:5000/admin"
echo ""
echo "💡 From other devices on your network:"
echo "   http://YOUR_IP_ADDRESS:5000"
echo "   http://YOUR_IP_ADDRESS:5000/admin"
echo ""
echo "📝 Press Ctrl+C to stop the server"
echo ""
echo "======================================================"
echo ""

# Run the web deployment script with analytics
exec $PYTHON_EXEC web_deploy_analytics.py
