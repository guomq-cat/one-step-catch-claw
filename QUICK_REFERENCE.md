# 🚀 Quick Reference - One-Step Catch Claw Web Version

## ⚡ 30-Second Setup

```bash
# Step 1: Install dependencies
pip install -r requirements-web.txt

# Step 2: Start web server
python3 web_deploy.py

# Step 3: Open browser
# Navigate to: http://localhost:5000
```

## 🎯 Common Commands

### Web Version
```bash
# Quick start (auto-installs dependencies)
./run-web.sh

# Manual start
python3 web_deploy.py

# Install dependencies only
pip install -r requirements-web.txt
```

### CLI Version
```bash
# Quick start
./run.sh

# Direct execution
python3 deploy.py
```

## 🌐 Access URLs

| Location | URL |
|----------|-----|
| Localhost | http://localhost:5000 |
| Same machine | http://127.0.0.1:5000 |
| Network device | http://YOUR_IP:5000 |

## 🔍 Find Your IP

```bash
# macOS/Linux
ifconfig | grep "inet "

# Windows
ipconfig
```

## 📊 Deployment Steps (Visual)

1. ✓ Check Python (10%)
2. ✓ Check pip (15%)
3. ✓ Check Git (20%)
4. ✓ Clone Repository (40%)
5. ✓ Install Dependencies (60%)
6. ✓ Configure (75%)
7. ✓ Verify Installation (85%)
8. ✓ Create Shortcuts (90%)
9. ✓ Complete (100%)

## 🎨 Interface Elements

### Configuration Form
- **Installation Dir**: `~/openclaw` (default)
- **API Key**: Optional
- **Database URL**: Optional
- **Log Level**: INFO/DEBUG/WARNING/ERROR
- **Max Workers**: 4 (default)

### Progress Display
- Progress bar with percentage
- Current step indicator
- Animated loading spinner
- Status text

### Log Console
- Color-coded messages
- Auto-scroll toggle
- Clear button
- Timestamps

## 🔧 Troubleshooting

### Can't access port 5000?
```bash
# Check if port is in use
lsof -i :5000

# Change port (edit web_deploy.py)
socketio.run(app, host='0.0.0.0', port=8080)
```

### Dependencies missing?
```bash
# Install manually
pip install flask flask-socketio eventlet
```

### WebSocket not connecting?
```bash
# Ensure eventlet is installed
pip install eventlet

# Check browser console (F12)
```

## 📱 Mobile Access

1. Find your computer's IP address
2. Make sure firewall allows port 5000
3. Open phone/tablet browser
4. Navigate to: `http://YOUR_IP:5000`

## 🎯 Post-Deployment

After successful deployment:

```bash
# Add to PATH (macOS/Linux)
echo 'export PATH="$HOME/openclaw/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Or for zsh
echo 'export PATH="$HOME/openclaw/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Test installation
openclaw --help
```

## 📋 File Locations

After deployment, OpenClaw is installed at:

```
~/openclaw/
├── bin/
│   └── openclaw          # Launcher script
├── config.json           # Configuration
├── requirements.txt      # Dependencies
└── [OpenClaw source]     # Cloned repository
```

## 🆘 Quick Help

| Problem | Solution |
|---------|----------|
| Page won't load | Check server is running |
| WebSocket fails | Install eventlet |
| Port blocked | Change port in web_deploy.py |
| Python not found | Install Python 3.8+ |
| Permission denied | `chmod +x run-web.sh` |

## 🎓 Documentation Files

- **WEB_VERSION.md** - Complete web version guide
- **VERSIONS_COMPARISON.md** - CLI vs Web comparison
- **README.md** - Main documentation
- **QUICKSTART.md** - Quick start guide
- **FEATURES.md** - Feature list

## 💡 Pro Tips

1. **Bookmark the URL** - Save http://localhost:5000
2. **Keep terminal open** - Server runs while terminal is open
3. **Check logs** - Browser F12 console for debugging
4. **Auto-scroll** - Enable for best experience
5. **Share with team** - Give them your IP:5000

## 🎉 Success Indicators

You'll know it's working when you see:
- ✅ Flask server started message
- ✅ Page loads in browser
- ✅ WebSocket connected (browser console)
- ✅ System info displays correctly
- ✅ Deployment progresses smoothly

---

**Quick Start:** `./run-web.sh` → Open browser → Deploy! 🚀
