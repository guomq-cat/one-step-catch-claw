#!/usr/bin/env python3
"""
One-Step Catch Claw - Interactive OpenClaw Deployment Tool
A comprehensive interactive tool for deploying OpenClaw with one-click simplicity.
"""

import os
import sys
import subprocess
import platform
import shutil
import json
from pathlib import Path
from typing import Optional, Dict, List
import tempfile
import stat

# ANSI color codes for better UI
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class InteractiveDeployer:
    """Interactive OpenClaw Deployment Tool"""
    
    def __init__(self):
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
    
    def print_header(self, text: str):
        """Print formatted header"""
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")
    
    def print_success(self, text: str):
        """Print success message"""
        print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")
    
    def print_error(self, text: str):
        """Print error message"""
        print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")
    
    def print_warning(self, text: str):
        """Print warning message"""
        print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")
    
    def print_info(self, text: str):
        """Print info message"""
        print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")
    
    def run_command(self, command: List[str], cwd: Optional[str] = None, 
                   capture_output: bool = False, show_progress: bool = True) -> tuple:
        """Run shell command with error handling"""
        try:
            if show_progress:
                self.print_info(f"Executing: {' '.join(command)}")
            
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=capture_output,
                text=True,
                shell=False
            )
            
            if result.returncode != 0:
                if show_progress:
                    self.print_error(f"Command failed with code {result.returncode}")
                    if result.stderr:
                        print(f"Error: {result.stderr}")
                return False, result.stderr
            
            if capture_output:
                return True, result.stdout
            return True, ""
            
        except Exception as e:
            self.print_error(f"Command execution failed: {str(e)}")
            return False, str(e)
    
    def check_python(self) -> bool:
        """Check Python installation and version"""
        self.print_header("Python Check")
        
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
                    self.print_success(f"Found: {executable} - {version}")
                    
                    # Check version >= 3.8
                    version_info = sys.version_info
                    if version_info.major >= 3 and version_info.minor >= 8:
                        self.python_executable = executable
                        return True
                    else:
                        self.print_warning(f"Python 3.8+ required (found {version})")
            except FileNotFoundError:
                continue
        
        self.print_error("Python 3.8+ not found")
        return False
    
    def check_pip(self) -> bool:
        """Check pip installation"""
        self.print_header("pip Check")
        
        pip_commands = ['pip3', 'pip']
        for pip_cmd in pip_commands:
            try:
                result = subprocess.run(
                    [pip_cmd, '--version'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    self.print_success(f"Found: {pip_cmd}")
                    return True
            except FileNotFoundError:
                continue
        
        self.print_error("pip not found")
        self.print_info("Installing pip...")
        return self.install_pip()
    
    def install_pip(self) -> bool:
        """Install pip using get-pip.py"""
        try:
            self.print_info("Downloading get-pip.py...")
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
                self.print_success("pip installed successfully")
                return True
            return False
            
        except Exception as e:
            self.print_error(f"Failed to install pip: {str(e)}")
            return False
    
    def check_git(self) -> bool:
        """Check git installation"""
        self.print_header("Git Check")
        
        try:
            result = subprocess.run(
                ['git', '--version'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                self.print_success(f"Found: {result.stdout.strip()}")
                return True
        except FileNotFoundError:
            pass
        
        self.print_error("Git not found")
        self.print_info("Please install git from https://git-scm.com/")
        return False
    
    def select_install_location(self) -> bool:
        """Let user select installation location"""
        self.print_header("Installation Location")
        
        default_dir = os.path.join(os.path.expanduser("~"), "openclaw")
        print(f"Default installation directory: {default_dir}")
        print("\nOptions:")
        print("1. Use default location")
        print("2. Choose custom location")
        print("3. Use current directory")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            self.install_dir = default_dir
        elif choice == "2":
            custom_dir = input("Enter custom directory path: ").strip()
            self.install_dir = os.path.abspath(custom_dir)
        elif choice == "3":
            self.install_dir = os.getcwd()
        else:
            self.print_warning("Invalid choice, using default location")
            self.install_dir = default_dir
        
        self.print_info(f"Selected: {self.install_dir}")
        
        # Create directory if it doesn't exist
        try:
            os.makedirs(self.install_dir, exist_ok=True)
            self.print_success(f"Directory ready: {self.install_dir}")
            return True
        except Exception as e:
            self.print_error(f"Failed to create directory: {str(e)}")
            return False
    
    def clone_openclaw(self) -> bool:
        """Clone OpenClaw repository"""
        self.print_header("Cloning OpenClaw")
        
        repo_url = "https://github.com/ChangWinde/OpenClaw.git"
        
        # Check if directory is empty
        if os.listdir(self.install_dir):
            self.print_warning("Installation directory is not empty")
            choice = input("Continue anyway? (y/n): ").strip().lower()
            if choice != 'y':
                return False
        
        success, _ = self.run_command(
            ['git', 'clone', repo_url, '.'],
            cwd=self.install_dir,
            show_progress=True
        )
        
        if success:
            self.print_success("OpenClaw cloned successfully")
            return True
        else:
            self.print_error("Failed to clone OpenClaw")
            return False
    
    def install_dependencies(self) -> bool:
        """Install OpenClaw dependencies"""
        self.print_header("Installing Dependencies")
        
        requirements_files = [
            'requirements.txt',
            'requirements-dev.txt',
            'setup.py'
        ]
        
        installed = False
        
        for req_file in requirements_files:
            req_path = os.path.join(self.install_dir, req_file)
            if os.path.exists(req_path):
                self.print_info(f"Installing from {req_file}")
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
            self.print_info("Running setup.py")
            success, _ = self.run_command(
                [self.python_executable or 'python3', 'setup.py', 'develop'],
                cwd=self.install_dir,
                show_progress=True
            )
            if success:
                installed = True
        
        if installed:
            self.print_success("Dependencies installed")
            return True
        else:
            self.print_warning("No requirements file found, skipping dependency installation")
            return True
    
    def configure_openclaw(self) -> bool:
        """Configure OpenClaw"""
        self.print_header("Configuration")
        
        self.print_info("OpenClaw configuration")
        
        # Example configuration options
        config_options = {
            'api_key': '',
            'database_url': '',
            'log_level': 'INFO',
            'max_workers': '4'
        }
        
        print("\nConfiguration options (press Enter to skip):")
        for key in config_options:
            value = input(f"{key}: ").strip()
            if value:
                config_options[key] = value
        
        # Save configuration
        config_file = os.path.join(self.install_dir, 'config.json')
        try:
            with open(config_file, 'w') as f:
                json.dump(config_options, f, indent=2)
            self.print_success(f"Configuration saved to {config_file}")
            self.config = config_options
            return True
        except Exception as e:
            self.print_error(f"Failed to save configuration: {str(e)}")
            return False
    
    def verify_installation(self) -> bool:
        """Verify OpenClaw installation"""
        self.print_header("Verifying Installation")
        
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
            self.print_success("Installation verified")
            print(output)
            return True
        else:
            self.print_error("Installation verification failed")
            return False
    
    def create_shortcuts(self) -> bool:
        """Create system shortcuts and aliases"""
        self.print_header("Creating Shortcuts")
        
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
        
        self.print_success(f"Launcher script created: {launcher_script}")
        self.print_info(f"Add {bin_dir} to your PATH to use 'openclaw' command")
        
        return True
    
    def display_summary(self):
        """Display installation summary"""
        self.print_header("Installation Summary")
        
        summary = f"""
Installation Directory: {self.install_dir}
Python Executable: {self.python_executable or 'N/A'}
System: {self.system_info['os']} {self.system_info['os_version']}
Python Version: {self.system_info['python_version']}

Next Steps:
1. Add '{os.path.join(self.install_dir, 'bin')}' to your PATH
2. Configure OpenClaw settings in config.json
3. Run 'openclaw' to start

Configuration File: {os.path.join(self.install_dir, 'config.json')}
Launcher Script: {os.path.join(self.install_dir, 'bin', 'openclaw')}
"""
        
        print(summary)
        self.print_success("OpenClaw deployment completed!")
    
    def main_menu(self):
        """Display main menu"""
        while True:
            self.print_header("One-Step Catch Claw")
            print("Interactive OpenClaw Deployment Tool\n")
            print("1. Quick Deploy (Automatic)")
            print("2. Custom Deploy (Step-by-step)")
            print("3. Check System Requirements")
            print("4. View Installation Guide")
            print("5. Exit")
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == "1":
                self.quick_deploy()
            elif choice == "2":
                self.custom_deploy()
            elif choice == "3":
                self.check_requirements()
            elif choice == "4":
                self.show_guide()
            elif choice == "5":
                self.print_info("Goodbye!")
                break
            else:
                self.print_warning("Invalid choice, please try again")
            
            input("\nPress Enter to continue...")
    
    def check_requirements(self):
        """Check all system requirements"""
        self.print_header("System Requirements Check")
        
        checks = {
            'Python 3.8+': self.check_python(),
            'pip': self.check_pip(),
            'Git': self.check_git()
        }
        
        print("\n" + "=" * 60)
        print("Requirements Summary:")
        print("=" * 60)
        for check, passed in checks.items():
            status = f"{Colors.OKGREEN}PASS{Colors.ENDC}" if passed else f"{Colors.FAIL}FAIL{Colors.ENDC}"
            print(f"{check}: {status}")
        
        all_passed = all(checks.values())
        if all_passed:
            self.print_success("All requirements met!")
        else:
            self.print_error("Some requirements are missing. Please install them first.")
        
        return all_passed
    
    def quick_deploy(self):
        """Quick automatic deployment"""
        self.print_header("Quick Deploy")
        self.print_info("This will automatically deploy OpenClaw with default settings\n")
        
        steps = [
            ("Checking Python", self.check_python),
            ("Checking pip", self.check_pip),
            ("Checking Git", self.check_git),
            ("Selecting Install Location", self.select_install_location),
            ("Cloning Repository", self.clone_openclaw),
            ("Installing Dependencies", self.install_dependencies),
            ("Configuring", self.configure_openclaw),
            ("Verifying Installation", self.verify_installation),
            ("Creating Shortcuts", self.create_shortcuts)
        ]
        
        for step_name, step_func in steps:
            print(f"\n{Colors.BOLD}Step: {step_name}{Colors.ENDC}")
            if not step_func():
                self.print_error(f"Failed at step: {step_name}")
                choice = input("Continue anyway? (y/n): ").strip().lower()
                if choice != 'y':
                    return
        
        self.display_summary()
    
    def custom_deploy(self):
        """Custom step-by-step deployment"""
        self.print_header("Custom Deploy")
        self.print_info("Manual step-by-step deployment\n")
        
        # Pre-checks
        if not self.check_requirements():
            self.print_error("Please fix missing requirements before continuing")
            return
        
        # Installation steps
        if not self.select_install_location():
            return
        
        if not self.clone_openclaw():
            return
        
        if not self.install_dependencies():
            self.print_warning("Dependency installation skipped")
        
        if not self.configure_openclaw():
            self.print_warning("Configuration skipped")
        
        if not self.verify_installation():
            self.print_warning("Verification failed, but installation may still work")
        
        if not self.create_shortcuts():
            self.print_warning("Shortcuts not created")
        
        self.display_summary()
    
    def show_guide(self):
        """Show installation guide"""
        self.print_header("Installation Guide")
        
        guide = """
OpenClaw Installation Guide
============================

Prerequisites:
- Python 3.8 or higher
- pip (Python package manager)
- Git

Quick Start:
1. Select "Quick Deploy" from the main menu
2. Choose installation location
3. Wait for automatic installation
4. Add OpenClaw to your PATH
5. Configure settings as needed

Manual Installation:
1. Clone the repository:
   git clone https://github.com/ChangWinde/OpenClaw.git

2. Navigate to directory:
   cd OpenClaw

3. Install dependencies:
   pip install -r requirements.txt

4. Configure:
   Edit config.json with your settings

5. Run:
   python -m openclaw

For more information, visit:
https://github.com/ChangWinde/OpenClaw

Troubleshooting:
- Ensure Python 3.8+ is installed
- Check pip is working: pip --version
- Verify git is installed: git --version
- Check network connection for cloning
"""
        
        print(guide)


def main():
    """Main entry point"""
    try:
        deployer = InteractiveDeployer()
        deployer.main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}Deployment interrupted by user{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.FAIL}Unexpected error: {str(e)}{Colors.ENDC}")
        sys.exit(1)


if __name__ == "__main__":
    main()
