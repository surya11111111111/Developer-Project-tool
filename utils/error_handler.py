import os
import sys
import subprocess
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from utils.logger import logger

class ErrorCode:
    """Error codes for different types of failures."""
    
    # Git related errors
    GIT_CLONE_FAILED = "GIT_001"
    GIT_SSH_SETUP_FAILED = "GIT_002"
    GIT_BRANCH_SWITCH_FAILED = "GIT_003"
    GIT_AUTHENTICATION_FAILED = "GIT_004"
    
    # Network related errors
    NETWORK_TIMEOUT = "NET_001"
    NETWORK_CONNECTION_FAILED = "NET_002"
    NETWORK_DNS_FAILED = "NET_003"
    
    # Dependency related errors
    NODE_NOT_INSTALLED = "DEP_001"
    NPM_NOT_INSTALLED = "DEP_002"
    COMPOSER_NOT_INSTALLED = "DEP_003"
    PYTHON_NOT_INSTALLED = "DEP_004"
    PIP_NOT_INSTALLED = "DEP_005"
    
    # File system errors
    PERMISSION_DENIED = "FS_001"
    DISK_SPACE_INSUFFICIENT = "FS_002"
    FILE_NOT_FOUND = "FS_003"
    
    # Configuration errors
    INVALID_CONFIG = "CFG_001"
    MISSING_REQUIRED_FIELD = "CFG_002"

class ErrorSolution:
    
    """Provides solutions for different error types."""
    
    SOLUTIONS = {
        ErrorCode.GIT_CLONE_FAILED: [
            "Check if the repository URL is correct",
            "Verify you have access to the repository",
            "Try using HTTPS instead of SSH or vice versa",
            "Check your internet connection"
        ],
        ErrorCode.GIT_SSH_SETUP_FAILED: [
            "Generate a new SSH key: ssh-keygen -t ed25519 -C 'your_email@example.com'",
            "Add SSH key to SSH agent: ssh-add ~/.ssh/id_ed25519",
            "Add public key to your GitHub account",
            "Test SSH connection: ssh -T git@github.com"
        ],
        ErrorCode.GIT_AUTHENTICATION_FAILED: [
            "Check your GitHub credentials",
            "Use personal access token for HTTPS",
            "Configure Git credentials: git config --global user.name 'Your Name'",
            "Configure Git email: git config --global user.email 'your_email@example.com'"
        ],
        ErrorCode.NETWORK_TIMEOUT: [
            "Check your internet connection",
            "Try again in a few minutes",
            "Use a different network if available",
            "Check if GitHub is accessible"
        ],
        ErrorCode.NETWORK_CONNECTION_FAILED: [
            "Check your internet connection",
            "Verify firewall settings",
            "Try using a VPN if behind corporate firewall",
            "Check DNS settings"
        ],
        ErrorCode.NODE_NOT_INSTALLED: [
            "Install Node.js from https://nodejs.org/",
            "Use nvm to install Node.js: curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash",
            "On Ubuntu/Debian: sudo apt install nodejs npm",
            "On macOS: brew install node"
        ],
        ErrorCode.NPM_NOT_INSTALLED: [
            "Install npm: sudo apt install npm (Ubuntu/Debian)",
            "Update npm: npm install -g npm@latest",
            "Clear npm cache: npm cache clean --force"
        ],
        ErrorCode.COMPOSER_NOT_INSTALLED: [
            "Install Composer: curl -sS https://getcomposer.org/installer | php",
            "Move to global: sudo mv composer.phar /usr/local/bin/composer",
            "On Ubuntu: sudo apt install composer"
        ],
        ErrorCode.PYTHON_NOT_INSTALLED: [
            "Install Python from https://python.org/",
            "On Ubuntu: sudo apt install python3",
            "On macOS: brew install python",
            "Use pyenv for version management"
        ],
        ErrorCode.PIP_NOT_INSTALLED: [
            "Install pip: python3 -m ensurepip --upgrade",
            "On Ubuntu: sudo apt install python3-pip",
            "Upgrade pip: python3 -m pip install --upgrade pip"
        ],
        # ErrorCode.DOCKER_NOT_INSTALLED: [
        #     "Install Docker from https://docker.com/",
        #     "On Ubuntu: sudo apt install docker.io docker-compose",
        #     "On macOS: brew install --cask docker",
        #     "Add user to docker group: sudo usermod -aG docker $USER"
        # ],
        ErrorCode.PERMISSION_DENIED: [
            "Check file permissions: ls -la",
            "Change permissions: chmod +x filename",
            "Use sudo if required",
            "Check ownership: chown user:group filename"
        ],
        ErrorCode.DISK_SPACE_INSUFFICIENT: [
            "Check disk space: df -h",
            "Clean up unnecessary files",
            "Remove old log files",
            "Clear package manager cache"
        ]
    }
    
    @classmethod
    def get_solutions(cls, error_code: str) -> List[str]:
        """Get solutions for a specific error code."""
        return cls.SOLUTIONS.get(error_code, ["Contact support for assistance"])

class ErrorRecovery:
    """Handles error recovery operations."""
    
    @staticmethod
    def check_system_requirements() -> Dict[str, bool]:
        """Check if required tools are installed."""
        requirements = {
            "git": False,
            "node": False,
            "npm": False,
            "composer": False,
            "python3": False,
            "pip3": False,
            "docker": False
        }
        
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            requirements["git"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["node", "--version"], capture_output=True, check=True)
            requirements["node"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["npm", "--version"], capture_output=True, check=True)
            requirements["npm"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["composer", "--version"], capture_output=True, check=True)
            requirements["composer"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["python3", "--version"], capture_output=True, check=True)
            requirements["python3"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["pip3", "--version"], capture_output=True, check=True)
            requirements["pip3"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        try:
            subprocess.run(["docker", "--version"], capture_output=True, check=True)
            requirements["docker"] = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        return requirements
    
    @staticmethod
    def check_disk_space(path: str = ".") -> Tuple[bool, str]:
        """Check available disk space."""
        try:
            stat = os.statvfs(path)
            free_bytes = stat.f_frsize * stat.f_bavail
            free_gb = free_bytes / (1024**3)
            
            if free_gb < 1.0:  # Less than 1GB
                return False, f"Only {free_gb:.2f}GB available"
            return True, f"{free_gb:.2f}GB available"
        except OSError:
            return False, "Unable to check disk space"
    
    @staticmethod
    def check_network_connectivity() -> bool:
        """Check basic network connectivity."""
        try:
            subprocess.run(["ping", "-c", "1", "8.8.8.8"], 
                         capture_output=True, check=True, timeout=10)
            return True
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    @staticmethod
    def cleanup_failed_setup(project_path: str) -> bool:
        """Clean up files from failed setup."""
        try:
            project_dir = Path(project_path)
            if project_dir.exists() and project_dir.is_dir():
                import shutil
                shutil.rmtree(project_dir)
                logger.info(f"Cleaned up failed setup at {project_path}")
                return True
        except Exception as e:
            logger.error(f"Failed to cleanup {project_path}: {str(e)}")
            return False
        return False

class DetailedError(Exception):
    """Enhanced exception with detailed error information."""
    
    def __init__(self, message: str, error_code: str, context: Dict[str, Any] = None):
        super().__init__(message)
        self.error_code = error_code
        self.context = context or {}
        self.solutions = ErrorSolution.get_solutions(error_code)
    
    def __str__(self):
        return f"[{self.error_code}] {super().__str__()}"
    
    def get_detailed_message(self) -> str:
        """Get detailed error message with solutions."""
        message = f"\n❌ Error: {self.error_code}\n"
        message += f"📝 Description: {super().__str__()}\n"
        
        if self.context:
            message += f"🔍 Context: {self.context}\n"
        
        if self.solutions:
            message += "\n💡 Possible Solutions:\n"
            for i, solution in enumerate(self.solutions, 1):
                message += f"   {i}. {solution}\n"
        
        return message

class ErrorHandler:
    """Main error handling class."""
    
    def __init__(self):
        self.recovery = ErrorRecovery()
    
    def handle_git_error(self, error: Exception, operation: str) -> DetailedError:
        """Handle Git-related errors."""
        if "Authentication failed" in str(error):
            return DetailedError(
                f"Git authentication failed during {operation}",
                ErrorCode.GIT_AUTHENTICATION_FAILED,
                {"operation": operation, "original_error": str(error)}
            )
        elif "Repository not found" in str(error):
            return DetailedError(
                f"Repository not found during {operation}",
                ErrorCode.GIT_CLONE_FAILED,
                {"operation": operation, "original_error": str(error)}
            )
        else:
            return DetailedError(
                f"Git operation failed: {operation}",
                ErrorCode.GIT_CLONE_FAILED,
                {"operation": operation, "original_error": str(error)}
            )
    
    def handle_network_error(self, error: Exception, operation: str) -> DetailedError:
        """Handle network-related errors."""
        if "timeout" in str(error).lower():
            return DetailedError(
                f"Network timeout during {operation}",
                ErrorCode.NETWORK_TIMEOUT,
                {"operation": operation, "original_error": str(error)}
            )
        else:
            return DetailedError(
                f"Network connection failed during {operation}",
                ErrorCode.NETWORK_CONNECTION_FAILED,
                {"operation": operation, "original_error": str(error)}
            )
    
    def handle_dependency_error(self, tool: str, operation: str) -> DetailedError:
        """Handle dependency-related errors."""
        error_codes = {
            "node": ErrorCode.NODE_NOT_INSTALLED,
            "npm": ErrorCode.NPM_NOT_INSTALLED,
            "composer": ErrorCode.COMPOSER_NOT_INSTALLED,
            "python": ErrorCode.PYTHON_NOT_INSTALLED,
            "pip": ErrorCode.PIP_NOT_INSTALLED,
        }
        
        error_code = error_codes.get(tool, ErrorCode.MISSING_REQUIRED_FIELD)
        return DetailedError(
            f"{tool.title()} is not installed or not in PATH",
            error_code,
            {"tool": tool, "operation": operation}
        )
    
    def log_and_handle_error(self, error: Exception, context: str = "") -> None:
        """Log error and provide detailed information."""
        if isinstance(error, DetailedError):
            logger.error(error.get_detailed_message())
        else:
            logger.error(f"Unexpected error in {context}: {str(error)}", exc_info=error)
    
    def suggest_recovery_action(self, error_code: str) -> str:
        """Suggest recovery action based on error code."""
        if error_code.startswith("GIT_"):
            return "Try running the setup again with different authentication method"
        elif error_code.startswith("NET_"):
            return "Check your internet connection and try again"
        elif error_code.startswith("DEP_"):
            return "Install the missing dependency and try again"
        elif error_code.startswith("FS_"):
            return "Check file permissions and disk space"
        else:
            return "Review the error details and try again"

# Global error handler instance
error_handler = ErrorHandler() 