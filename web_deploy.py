#!/usr/bin/env python3
"""
One-Step Catch Claw - Web-Based Interactive Deployment Tool
A comprehensive web interface for deploying OpenClaw with visual feedback.
"""

import os
import sys
import subprocess
import platform
import shutil
import json
import threading
import time
from pathlib import Path
from typing import Optional, Dict, List
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import stat

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'one-step-catch-claw-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global deployment state
deployment_state = {
    'in_progress': False,
    'current_step': None,
    'progress': 0,
    'logs': [],
    'success': False,
    'completed': False
}


class WebDeployer:
    """Web-based OpenClaw Deployment Tool"""
    
    def __init__(self, socketio=None):
        self.socketio = socketio
        self.install_dir = None
        self.python_executable = None
        self.config = {}
        self.system_info = self._get_system_info()
        
    def _get_system_info(self) -> Dict:
        """Get system information"""
        return {
            'os': platform.system(),
            'os_version': platform.version(),
            'machine': platform.machine(),
            'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            'cwd': os.getcwd()
        }
    
    def emit_log(self, message: str, level: str = 'info'):
        """Emit log message to WebSocket clients"""
        global deployment_state
        log_entry = {
            'message': message,
            'level': level,
            'timestamp': time.strftime('%H:%M:%S')
        }
        deployment_state['logs'].append(log_entry)
        
        if self.socketio:
            self.socketio.emit('log', log_entry)
    
    def update_progress(self, step: str, progress: int):
        """Update progress to WebSocket clients"""
        global deployment_state
        deployment_state['current_step'] = step
        deployment_state['progress'] = progress
        
        if self.socketio:
            self.socketio.emit('progress', {
                'step': step,
                'progress': progress
            })
    
    def run_command(self, command: List[str], cwd: Optional[str] = None, 
                   capture_output: bool = False, show_progress: bool = True) -> tuple:
        """Run shell command with error handling"""
        try:
            self.emit_log(f"Executing: {' '.join(command)}", 'info')
            
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=capture_output,
                text=True,
                shell=False
            )
            
            if result.returncode != 0:
                self.emit_log(f"Command failed with code {result.returncode}", 'error')
                if result.stderr:
                    self.emit_log(f"Error: {result.stderr}", 'error')
                return False, result.stderr
            
            if capture_output:
                self.emit_log(result.stdout.strip(), 'success')
            return True, ""
            
        except Exception as e:
            self.emit_log(f"Command execution failed: {str(e)}", 'error')
            return False, str(e)
    
    def check_python(self) -> bool:
        """Check Python installation and version"""
        self.update_progress("Checking Python", 10)
        self.emit_log("Checking Python installation...", 'info')
        
        python_executables = ['python3', 'python']
        for executable in python_executables:
            try:
                result = subprocess.run(
                    [executable, '--version'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    version = result.stdout.strip()
                    self.emit_log(f"Found: {executable} - {version}", 'success')
                    
                    # Check version >= 3.8
                    version_info = sys.version_info
                    if version_info.major >= 3 and version_info.minor >= 8:
                        self.python_executable = executable
                        return True
                    else:
                        self.emit_log(f"Python 3.8+ required (found {version})", 'warning')
            except FileNotFoundError:
                continue
        
        self.emit_log("Python 3.8+ not found", 'error')
        return False
    
    def check_pip(self) -> bool:
        """Check pip installation"""
        self.update_progress("Checking pip", 15)
        self.emit_log("Checking pip installation...", 'info')
        
        pip_commands = ['pip3', 'pip']
        for pip_cmd in pip_commands:
            try:
                result = subprocess.run(
                    [pip_cmd, '--version'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    self.emit_log(f"Found: {pip_cmd}", 'success')
                    return True
            except FileNotFoundError:
                continue
        
        self.emit_log("pip not found", 'error')
        self.emit_log("Installing pip...", 'info')
        return self.install_pip()
    
    def install_pip(self) -> bool:
        """Install pip using get-pip.py"""
        try:
            self.emit_log("Downloading get-pip.py...", 'info')
            import urllib.request
            urllib.request.urlretrieve(
                "https://bootstrap.pypa.io/get-pip.py",
                "get-pip.py"
            )
            
            success, _ = self.run_command(
                [self.python_executable or 'python3', 'get-pip.py'],
                show_progress=True
            )
            
            # Cleanup
            if os.path.exists("get-pip.py"):
                os.remove("get-pip.py")
            
            if success:
                self.emit_log("pip installed successfully", 'success')
                return True
            return False
            
        except Exception as e:
            self.emit_log(f"Failed to install pip: {str(e)}", 'error')
            return False
    
    def check_git(self) -> bool:
        """Check git installation"""
        self.update_progress("Checking Git", 20)
        self.emit_log("Checking Git installation...", 'info')
        
        try:
            result = subprocess.run(
                ['git', '--version'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                self.emit_log(f"Found: {result.stdout.strip()}", 'success')
                return True
        except FileNotFoundError:
            pass
        
        self.emit_log("Git not found", 'error')
        self.emit_log("Please install git from https://git-scm.com/", 'warning')
        return False
    
    def clone_openclaw(self, install_dir: str) -> bool:
        """Clone OpenClaw repository"""
        self.update_progress("Cloning OpenClaw", 40)
        self.emit_log(f"Cloning to: {install_dir}", 'info')
        
        repo_url = "https://github.com/ChangWinde/OpenClaw.git"
        
        # Create directory if it doesn't exist
        os.makedirs(install_dir, exist_ok=True)
        
        # Check if directory is empty
        if os.listdir(install_dir):
            self.emit_log("Installation directory is not empty", 'warning')
        
        success, _ = self.run_command(
            ['git', 'clone', repo_url, '.'],
            cwd=install_dir,
            show_progress=True
        )
        
        if success:
            self.emit_log("OpenClaw cloned successfully", 'success')
            return True
        else:
            self.emit_log("Failed to clone OpenClaw", 'error')
            return False
    
    def install_dependencies(self) -> bool:
        """Install OpenClaw dependencies"""
        self.update_progress("Installing Dependencies", 60)
        self.emit_log("Installing dependencies...", 'info')
        
        requirements_files = [
            'requirements.txt',
            'requirements-dev.txt',
            'setup.py'
        ]
        
        installed = False
        
        for req_file in requirements_files:
            req_path = os.path.join(self.install_dir, req_file)
            if os.path.exists(req_path):
                self.emit_log(f"Installing from {req_file}", 'info')
                success, _ = self.run_command(
                    [self.python_executable or 'python3', '-m', 'pip', 'install', '-r', req_path],
                    cwd=self.install_dir,
                    show_progress=True
                )
                if success:
                    installed = True
        
        # Check for setup.py
        setup_path = os.path.join(self.install_dir, 'setup.py')
        if os.path.exists(setup_path):
            self.emit_log("Running setup.py", 'info')
            success, _ = self.run_command(
                [self.python_executable or 'python3', 'setup.py', 'develop'],
                cwd=self.install_dir,
                show_progress=True
            )
            if success:
                installed = True
        
        if installed:
            self.emit_log("Dependencies installed", 'success')
            return True
        else:
            self.emit_log("No requirements file found, skipping dependency installation", 'warning')
            return True
    
    def configure_openclaw(self, config_data: Dict) -> bool:
        """Configure OpenClaw"""
        self.update_progress("Configuring OpenClaw", 75)
        self.emit_log("Saving configuration...", 'info')
        
        # Save configuration
        config_file = os.path.join(self.install_dir, 'config.json')
        try:
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            self.emit_log(f"Configuration saved to {config_file}", 'success')
            self.config = config_data
            return True
        except Exception as e:
            self.emit_log(f"Failed to save configuration: {str(e)}", 'error')
            return False
    
    def verify_installation(self) -> bool:
        """Verify OpenClaw installation"""
        self.update_progress("Verifying Installation", 85)
        self.emit_log("Verifying installation...", 'info')
        
        # Try to import openclaw
        test_script = """
import sys
sys.path.insert(0, '{}')
try:
    import openclaw
    print("OpenClaw imported successfully")
    print(f"Version: {{getattr(openclaw, '__version__', 'unknown')}}")
    exit(0)
except ImportError as e:
    print(f"Failed to import OpenClaw: {{e}}")
    exit(1)
""".format(self.install_dir)
        
        success, output = self.run_command(
            [self.python_executable or 'python3', '-c', test_script],
            cwd=self.install_dir,
            capture_output=True,
            show_progress=True
        )
        
        if success:
            self.emit_log("Installation verified", 'success')
            self.emit_log(output, 'info')
            return True
        else:
            self.emit_log("Installation verification failed", 'error')
            return False
    
    def create_shortcuts(self) -> bool:
        """Create system shortcuts and aliases"""
        self.update_progress("Creating Shortcuts", 90)
        self.emit_log("Creating launcher script...", 'info')
        
        # Create executable script
        bin_dir = os.path.join(self.install_dir, 'bin')
        os.makedirs(bin_dir, exist_ok=True)
        
        script_content = f"""#!/bin/bash
# OpenClaw launcher script
cd "{self.install_dir}"
exec {self.python_executable or 'python3'} -m openclaw "$@"
"""
        
        launcher_script = os.path.join(bin_dir, 'openclaw')
        with open(launcher_script, 'w') as f:
            f.write(script_content)
        
        # Make executable
        os.chmod(launcher_script, os.stat(launcher_script).st_mode | stat.S_IEXEC)
        
        self.emit_log(f"Launcher script created: {launcher_script}", 'success')
        self.emit_log(f"Add {bin_dir} to your PATH to use 'openclaw' command", 'info')
        
        return True
    
    def deploy(self, install_dir: str, config: Dict) -> bool:
        """Execute full deployment"""
        global deployment_state
        deployment_state['in_progress'] = True
        deployment_state['success'] = False
        deployment_state['completed'] = False
        
        try:
            self.install_dir = install_dir
            
            steps = [
                ("Checking Python", self.check_python),
                ("Checking pip", self.check_pip),
                ("Checking Git", self.check_git),
                ("Cloning Repository", lambda: self.clone_openclaw(install_dir)),
                ("Installing Dependencies", self.install_dependencies),
                ("Configuring", lambda: self.configure_openclaw(config)),
                ("Verifying Installation", self.verify_installation),
                ("Creating Shortcuts", self.create_shortcuts)
            ]
            
            for step_name, step_func in steps:
                if not step_func():
                    self.emit_log(f"Failed at step: {step_name}", 'error')
                    deployment_state['in_progress'] = False
                    return False
            
            self.update_progress("Completed", 100)
            self.emit_log("OpenClaw deployment completed successfully!", 'success')
            deployment_state['success'] = True
            deployment_state['completed'] = True
            return True
            
        except Exception as e:
            self.emit_log(f"Deployment failed: {str(e)}", 'error')
            deployment_state['success'] = False
            deployment_state['completed'] = True
            return False
        finally:
            deployment_state['in_progress'] = False


# Global deployer instance
deployer = WebDeployer(socketio)


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/api/system-info')
def get_system_info():
    """Get system information"""
    return jsonify(deployer.system_info)


@app.route('/api/check-requirements')
def check_requirements():
    """Check system requirements"""
    results = {
        'python': deployer.check_python(),
        'pip': deployer.check_pip(),
        'git': deployer.check_git()
    }
    return jsonify(results)


@app.route('/api/deploy', methods=['POST'])
def start_deployment():
    """Start deployment process"""
    global deployment_state
    
    if deployment_state['in_progress']:
        return jsonify({'error': 'Deployment already in progress'}), 400
    
    data = request.json
    install_dir = data.get('install_dir', os.path.join(os.path.expanduser("~"), "openclaw"))
    config = data.get('config', {})
    
    # Reset state
    deployment_state = {
        'in_progress': False,
        'current_step': None,
        'progress': 0,
        'logs': [],
        'success': False,
        'completed': False
    }
    
    # Start deployment in background thread
    thread = threading.Thread(target=deployer.deploy, args=(install_dir, config))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'Deployment started', 'status': 'running'})


@app.route('/api/status')
def get_status():
    """Get current deployment status"""
    global deployment_state
    return jsonify(deployment_state)


@app.route('/api/reset')
def reset_status():
    """Reset deployment status"""
    global deployment_state
    deployment_state = {
        'in_progress': False,
        'current_step': None,
        'progress': 0,
        'logs': [],
        'success': False,
        'completed': False
    }
    return jsonify({'message': 'Status reset'})


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    emit('connected', {'message': 'Connected to deployment server'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    pass


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("One-Step Catch Claw - Web Interface")
    print("=" * 60)
    print("\nStarting web server...")
    print("Open your browser to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
