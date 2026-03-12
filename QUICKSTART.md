# Quick Start Guide

## 🚀 30-Second Setup

```bash
# 1. Clone this repository (if not already done)
git clone https://github.com/YOUR_USERNAME/one-step-catch-claw.git
cd one-step-catch-claw

# 2. Make executable (macOS/Linux)
chmod +x run.sh

# 3. Run the deployment tool
./run.sh
```

## 📋 What You'll Get

After deployment, OpenClaw will be installed in:
- **Default location**: `~/openclaw`
- **Launcher**: `~/openclaw/bin/openclaw`
- **Config**: `~/openclaw/config.json`

## 🎯 Deployment Options

### Option 1: Quick Deploy (Recommended for most users)
- Fully automatic
- Default settings
- ~2-5 minutes

### Option 2: Custom Deploy
- Step-by-step control
- Choose installation location
- Manual configuration
- ~5-10 minutes

## ✅ Post-Installation

### Add to PATH (macOS/Linux)
```bash
echo 'export PATH="$HOME/openclaw/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Or for zsh:
```bash
echo 'export PATH="$HOME/openclaw/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Test Installation
```bash
openclaw --help
# or
python -m openclaw
```

## 🔧 Common Issues

### "Permission denied"
```bash
chmod +x run.sh deploy.py
```

### "Python not found"
Install Python 3.8+:
- macOS: `brew install python@3.9`
- Ubuntu: `sudo apt-get install python3 python3-pip`
- Windows: Download from python.org

### "Git not found"
Install Git:
- macOS: `brew install git`
- Ubuntu: `sudo apt-get install git`
- Windows: Download from git-scm.com

## 📞 Need Help?

1. Check the main README.md for detailed documentation
2. Review error messages carefully
3. Ensure all prerequisites are met
4. Check network connection

---

**Happy deploying! 🎉**
