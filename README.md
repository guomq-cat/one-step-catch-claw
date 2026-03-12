# One-Step Catch Claw 🦅

Interactive deployment tool for one-click OpenClaw installation and configuration.

## ✨ What's New in v2.0

🌐 **Web Version Now Available!** - Beautiful visual interface with real-time progress tracking

- 🎨 Modern web UI with gradient design
- 📊 Real-time progress bar and logs
- 🔔 Live status updates via WebSocket
- 📱 Responsive design (works on all devices)
- 🌍 Access from anywhere on your network

## Features

✨ **One-Click Deployment** - Fully automated installation process
🎯 **Interactive Menu** - User-friendly guided interface
🔍 **System Checks** - Automatic prerequisite validation
⚙️ **Custom Configuration** - Flexible setup options
📦 **Cross-Platform** - Works on macOS, Linux, and Windows
🚀 **Quick Start** - Get OpenClaw running in minutes

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

## Quick Start

### 🌐 Web Version (Recommended)

```bash
# Install dependencies
pip install -r requirements-web.txt

# Start web server
python3 web_deploy.py
# OR use the launcher script
chmod +x run-web.sh
./run-web.sh

# Open browser to:
http://localhost:5000
```

### 💻 CLI Version

### Method 1: Using the launcher script (Recommended)

```bash
# Make the script executable
chmod +x run.sh

# Run the deployment tool
./run.sh
```

### Method 2: Direct Python execution

```bash
# Run the deployment script directly
python3 deploy.py
```

## Usage

When you run the tool, you'll see the main menu:

```
=====================================================
           One-Step Catch Claw           
=====================================================

Interactive OpenClaw Deployment Tool

1. Quick Deploy (Automatic)
2. Custom Deploy (Step-by-step)
3. Check System Requirements
4. View Installation Guide
5. Exit
```

### Options Explained

1. **Quick Deploy** - Fully automatic deployment with default settings
   - Checks all prerequisites
   - Clones OpenClaw repository
   - Installs dependencies
   - Creates configuration
   - Sets up shortcuts

2. **Custom Deploy** - Manual step-by-step deployment
   - Pre-checks system requirements
   - Lets you choose installation location
   - Step-by-step control over each phase

3. **Check System Requirements** - Verify your system is ready
   - Python version check
   - pip availability check
   - Git installation check

4. **View Installation Guide** - Display manual installation instructions

## Installation Steps (Automatic)

The Quick Deploy option performs these steps automatically:

1. ✅ **System Validation**
   - Python 3.8+ verification
   - pip installation check
   - Git installation check

2. 📁 **Location Selection**
   - Default: `~/openclaw`
   - Custom directory option
   - Current directory option

3. 📥 **Repository Cloning**
   - Clones OpenClaw from GitHub
   - Sets up in selected directory

4. 📦 **Dependency Installation**
   - Installs required Python packages
   - Runs setup.py if available

5. ⚙️ **Configuration**
   - Interactive configuration setup
   - Saves to `config.json`

6. ✅ **Verification**
   - Tests OpenClaw import
   - Validates installation

7. 🔧 **Shortcut Creation**
   - Creates launcher script
   - Adds to `bin/` directory

## Manual Installation

If you prefer manual installation:

```bash
# Clone the repository
git clone https://github.com/ChangWinde/OpenClaw.git

# Navigate to directory
cd OpenClaw

# Install dependencies
pip install -r requirements.txt

# Configure
# Edit config.json with your settings

# Run
python -m openclaw
```

## Configuration

After installation, configure OpenClaw by editing `config.json`:

```json
{
  "api_key": "your-api-key",
  "database_url": "your-database-url",
  "log_level": "INFO",
  "max_workers": "4"
}
```

## Adding to PATH

To use the `openclaw` command globally:

### macOS/Linux

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export PATH="$HOME/openclaw/bin:$PATH"
```

Then reload:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

### Windows

Add to System Environment Variables:
1. Right-click "This PC" → Properties
2. Advanced system settings
3. Environment Variables
4. Edit Path variable
5. Add: `C:\path\to\openclaw\bin`

## Troubleshooting

### Python not found
```bash
# Install Python 3.8+
# macOS
brew install python@3.9

# Ubuntu/Debian
sudo apt-get install python3 python3-pip

# Windows
# Download from https://www.python.org/downloads/
```

### pip not found
```bash
# Install pip
curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py
```

### Git not found
```bash
# Install git
# macOS
brew install git

# Ubuntu/Debian
sudo apt-get install git

# Windows
# Download from https://git-scm.com/download/win
```

### Permission denied
```bash
# Make scripts executable
chmod +x run.sh
chmod +x deploy.py
```

## Project Structure

```
one-step-catch-claw/
├── deploy.py          # Main deployment script
├── run.sh            # Bash launcher script
├── README.md         # This file
└── .qoder/           # IDE configuration
```

## Advanced Usage

### Silent Installation (for automation)

You can modify `deploy.py` to support command-line arguments for silent installation:

```python
# Example: Add argparse support
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--quiet', action='store_true')
parser.add_argument('--install-dir', type=str)
args = parser.parse_args()
```

### Custom Repository

To deploy from a different repository:

```python
# In deploy.py, modify line ~250
repo_url = "https://github.com/YOUR-USERNAME/OpenClaw.git"
```

## Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## License

This project is provided as-is for educational and deployment purposes.

## Support

For OpenClaw-specific issues, please refer to:
- Official Repository: https://github.com/ChangWinde/OpenClaw
- Documentation: Check the OpenClaw docs after installation

For deployment tool issues:
- Check troubleshooting section above
- Review error messages carefully
- Ensure all prerequisites are met

## Changelog

### Version 1.0.0
- Initial release
- Interactive menu system
- Quick and custom deployment modes
- System requirement checking
- Automatic dependency installation
- Configuration management
- Shortcut creation

---

**Made with ❤️ for easy OpenClaw deployment**
