#!/bin/bash
# One-Step Catch Claw - Web Version Quick Launcher

echo "======================================================"
echo "  One-Step Catch Claw - Web Interface"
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

# Check if Flask is installed
if ! $PYTHON_EXEC -c "import flask" 2>/dev/null; then
    echo "⚠️  Flask not found. Installing dependencies..."
    echo ""
    
    if [ -f "requirements-web.txt" ]; then
        $PYTHON_EXEC -m pip install -r requirements-web.txt
    else
        echo "Installing Flask and Flask-SocketIO..."
        $PYTHON_EXEC -m pip install flask flask-socketio eventlet
    fi
    
    if [ $? -ne 0 ]; then
        echo ""
        echo "❌ Failed to install dependencies"
        echo "Please run: pip install -r requirements-web.txt"
        exit 1
    fi
    echo ""
    echo "✓ Dependencies installed successfully"
    echo ""
fi

echo "✓ Flask is installed"
echo ""
echo "======================================================"
echo "  Starting Web Server"
echo "======================================================"
echo ""
echo "🌐 Access the deployment tool at:"
echo "   http://localhost:5000"
echo ""
echo "💡 From other devices on your network:"
echo "   http://YOUR_IP_ADDRESS:5000"
echo ""
echo "📝 Press Ctrl+C to stop the server"
echo ""
echo "======================================================"
echo ""

# Run the web deployment script
exec $PYTHON_EXEC web_deploy.py
