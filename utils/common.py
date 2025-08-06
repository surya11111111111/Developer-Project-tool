import subprocess
import os
from typing import Optional, Dict, Any
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.retry import retry_operation, GIT_RETRY_CONFIG, NETWORK_RETRY_CONFIG
from utils.terminal_ui import terminal_ui

def run_cmd(cmd: str, timeout: int = 300, capture_output: bool = True) -> Optional[str]:
    """
    Run shell command safely with enhanced error handling and logging.
    
    Args:
        cmd: Command to execute
        timeout: Timeout in seconds
        capture_output: Whether to capture and return output
    
    Returns:
        Command output as string or None if failed
    """
    logger.debug(f"Executing command: {cmd}")
    
    try:
        if capture_output:
            result = subprocess.run(
                cmd, 
                shell=True, 
                text=True, 
                capture_output=True,
                timeout=timeout,
                check=True
            )
            output = result.stdout.strip()
            logger.debug(f"Command succeeded: {cmd}")
            return output
        else:
            subprocess.run(
                cmd, 
                shell=True, 
                text=True,
                timeout=timeout,
                check=True
            )
            logger.debug(f"Command succeeded: {cmd}")
            return ""
            
    except subprocess.TimeoutExpired:
        error_msg = f"Command timed out after {timeout} seconds: {cmd}"
        logger.error(error_msg)
        raise DetailedError(error_msg, ErrorCode.NETWORK_TIMEOUT, {"command": cmd, "timeout": timeout})
        
    except subprocess.CalledProcessError as e:
        error_msg = f"Command failed with exit code {e.returncode}: {cmd}"
        if e.stderr:
            error_msg += f"\nError output: {e.stderr}"
        logger.error(error_msg)
        raise DetailedError(error_msg, ErrorCode.FILE_NOT_FOUND, {"command": cmd, "exit_code": e.returncode, "stderr": e.stderr})
        
    except FileNotFoundError:
        error_msg = f"Command not found: {cmd}"
        logger.error(error_msg)
        raise DetailedError(error_msg, ErrorCode.FILE_NOT_FOUND, {"command": cmd})
        
    except Exception as e:
        error_msg = f"Unexpected error executing command: {cmd}"
        logger.error(f"{error_msg}: {str(e)}")
        raise DetailedError(error_msg, ErrorCode.FILE_NOT_FOUND, {"command": cmd, "original_error": str(e)})

@retry_operation(
    max_attempts=3,
    base_delay=1.0,
    max_delay=10.0,
    operation_name="Git Command"
)
def run_git_cmd(cmd: str) -> Optional[str]:
    """
    Run git command with retry mechanism.
    
    Args:
        cmd: Git command to execute
    
    Returns:
        Command output or None if failed
    """
    return run_cmd(cmd)

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="Package Installation"
)
def run_install_cmd(cmd: str) -> Optional[str]:
    """
    Run package installation command with retry mechanism.
    
    Args:
        cmd: Installation command to execute
    
    Returns:
        Command output or None if failed
    """
    return run_cmd(cmd)

def check_command_exists(command: str) -> bool:
    """
    Check if a command exists in the system PATH.
    
    Args:
        command: Command to check
    
    Returns:
        True if command exists, False otherwise
    """
    try:
        subprocess.run([command, "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def get_system_info() -> Dict[str, Any]:
    """
    Get system information for debugging.
    
    Returns:
        Dictionary with system information
    """
    info = {
        "platform": os.name,
        "current_dir": os.getcwd(),
        "user": os.getenv("USER", "unknown"),
        "home": os.getenv("HOME", "unknown")
    }
    
    # Get available disk space
    try:
        stat = os.statvfs(".")
        free_bytes = stat.f_frsize * stat.f_bavail
        info["free_disk_gb"] = free_bytes / (1024**3)
    except OSError:
        info["free_disk_gb"] = "unknown"
    
    return info

def validate_environment() -> Dict[str, bool]:
    """
    Validate that required tools are available.
    
    Returns:
        Dictionary mapping tool names to availability status
    """
    # Start loading animation
    terminal_ui.start_loading("Validating environment...")
    
    tools = {
        "git": check_command_exists("git"),
        "node": check_command_exists("node"),
        "npm": check_command_exists("npm"),
        "composer": check_command_exists("composer"),
        "python3": check_command_exists("python3"),
        "pip3": check_command_exists("pip3"),
    }
    
    # Stop loading animation
    terminal_ui.stop_loading()
    
    # Print beautiful environment check results
    terminal_ui.print_environment_check(tools)
    
    # Log validation results for file logging
    # for tool, available in tools.items():
    #     if available:
    #         logger.info(f"✅ {tool} is available")
    #     else:
    #         logger.warning(f"⚠️ {tool} is not available")
    
    return tools

def safe_chdir(path: str) -> bool:
    """
    Safely change directory with error handling.
    
    Args:
        path: Directory path to change to
    
    Returns:
        True if successful, False otherwise
    """
    try:
        os.chdir(path)
        # logger.info(f"Changed directory to: {path}")
        return True
    except OSError as e:
        error_msg = f"Failed to change directory to {path}: {str(e)}"
        logger.error(error_msg)
        return False

def create_directory_if_not_exists(path: str) -> bool:
    """
    Create directory if it doesn't exist.
    
    Args:
        path: Directory path to create
    
    Returns:
        True if successful, False otherwise
    """
    try:
        os.makedirs(path, exist_ok=True)
        logger.debug(f"Directory ensured: {path}")
        return True
    except OSError as e:
        error_msg = f"Failed to create directory {path}: {str(e)}"
        logger.error(error_msg)
        return False
