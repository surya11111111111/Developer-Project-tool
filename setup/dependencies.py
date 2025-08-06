from typing import Dict, List, Optional, Tuple
from utils.common import run_install_cmd, validate_environment, safe_chdir
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.retry import retry_operation, INSTALL_RETRY_CONFIG
from setup.project_detection import (
    detected_frameworks, detected_build_tools, detected_monorepo,
    detected_microservices,
    get_environment_tools, get_project_root_path,
    get_has_package_json, get_has_composer_json, get_has_python,
)
from utils.terminal_ui import terminal_ui
from pathlib import Path

def install_dependencies():
    """Install dependencies with enhanced error handling and logging."""
    terminal_ui.print_header("DEPENDENCY MANAGEMENT")
    logger.log_operation("Dependency Installation", "started")
    
    try:
        # Ensure project detection has been run first
        if get_environment_tools() is None:
            logger.info("Project detection not run yet, running it now...")
            from setup.project_detection import project_detection
            project_detection()
        
        # Use environment_tools from project_detection
        tools = get_environment_tools()
        project_root = get_project_root_path()
        
        # Change to project root directory if different from current
        if project_root and project_root != Path("."):
            logger.info(f"Changing to project root directory: {project_root}")
            if safe_chdir(str(project_root)):
                terminal_ui.print_info(f"📁 Working in: {project_root}")
            else:
                logger.warning(f"Could not change to project root: {project_root}")
        
        terminal_ui.print_info("🔧 Installing dependencies...")
        
        # Track installation results
        installation_results = {
            "success": [],
            "failed": [],
            "skipped": []
        }
        
        # Handle Laravel + Frontend projects
        if get_has_composer_json() and get_has_package_json():
            logger.log_operation("Laravel + Frontend Installation", "started")
            terminal_ui.print_info("📦 Laravel + Frontend detected")
            
            # Install PHP dependencies
            if tools.get("composer", False):
                terminal_ui.start_loading("Installing composer dependencies...")
                if _install_composer_dependencies():
                    installation_results["success"].append("composer")
                    terminal_ui.stop_loading("Composer dependencies installed successfully")
                else:
                    installation_results["failed"].append("composer")
            else:
                installation_results["skipped"].append("composer")
                logger.warning("Composer not available, skipping PHP dependencies")
            
            # Install Node.js dependencies
            if tools.get("npm", False):
                terminal_ui.start_loading("Installing npm dependencies...")
                if _install_npm_dependencies():
                    installation_results["success"].append("npm")
                    terminal_ui.stop_loading("Npm dependencies installed successfully")
                else:
                    installation_results["failed"].append("npm")
                    terminal_ui.stop_loading("Npm dependencies installation failed")
            else:
                installation_results["skipped"].append("npm")
                logger.warning("npm not available, skipping Node.js dependencies")
            
            logger.log_operation("Laravel + Frontend Installation", "success" if not installation_results["failed"] else "failed")

        # Handle PHP-only projects
        elif get_has_composer_json():
            logger.log_operation("PHP Dependencies Installation", "started")
            terminal_ui.print_info("📦 PHP (Laravel) detected")
            
            if tools.get("composer", False):
                if _install_composer_dependencies():
                    installation_results["success"].append("composer")
                    logger.log_operation("PHP Dependencies Installation", "success")
                else:
                    installation_results["failed"].append("composer")
                    logger.log_operation("PHP Dependencies Installation", "failed")
            else:
                installation_results["skipped"].append("composer")
                logger.log_operation("PHP Dependencies Installation", "failed", "Composer not available")

        # Handle Node.js-only projects
        elif get_has_package_json():
            logger.log_operation("Node.js Dependencies Installation", "started")
            terminal_ui.print_info("📦 Node.js detected")
            
            if tools.get("npm", False):
                if _install_npm_dependencies():
                    installation_results["success"].append("npm")
                    logger.log_operation("Node.js Dependencies Installation", "success")
                else:
                    installation_results["failed"].append("npm")
                    logger.log_operation("Node.js Dependencies Installation", "failed")
            else:
                installation_results["skipped"].append("npm")
                logger.log_operation("Node.js Dependencies Installation", "failed", "npm not available")

        # Handle Python-only projects
        elif get_has_python():
            logger.log_operation("Python Dependencies Installation", "started")
            terminal_ui.print_info("🐍 Python detected")
            
            if tools.get("pip3", False):
                if _install_python_dependencies():
                    installation_results["success"].append("pip")
                    logger.log_operation("Python Dependencies Installation", "success")
                else:
                    installation_results["failed"].append("pip")
                    logger.log_operation("Python Dependencies Installation", "failed")
            else:
                installation_results["skipped"].append("pip")
                logger.log_operation("Python Dependencies Installation", "failed", "pip3 not available")

        else:
            logger.warning("Unknown project type")
            terminal_ui.print_warning("❓ Unknown project type")
            installation_results["skipped"].append("unknown")
        
        # Log installation summary
        _log_installation_summary(installation_results)
        
        # Check if any installations failed
        if installation_results["failed"]:
            logger.log_operation("Dependency Installation", "failed", f"Failed: {installation_results['failed']}")
            raise DetailedError(
                f"Dependency installation failed for: {', '.join(installation_results['failed'])}",
                ErrorCode.FILE_NOT_FOUND,
                {"failed_installations": installation_results["failed"]}
            )
        else:
            logger.log_operation("Dependency Installation", "success", f"Success: {installation_results['success']}")
            
    except DetailedError as e:
        logger.log_operation("Dependency Installation", "failed", str(e))
        error_handler.log_and_handle_error(e, "Dependency installation")
        raise
    except Exception as e:
        logger.log_operation("Dependency Installation", "failed", str(e))
        error_handler.log_and_handle_error(e, "Dependency installation")
        raise

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="Composer Install"
)
def _install_composer_dependencies() -> bool:
    """Install Composer dependencies with retry mechanism."""
    try:
        logger.info("Installing Composer dependencies...")
        
        # First try composer install
        result = run_install_cmd("composer update")
        if result is not None:
            logger.info("Composer dependencies installed successfully")
            return True
        
        # If composer install fails, try composer update to resolve lock file issues
        logger.info("Composer install failed, trying composer update to resolve lock file issues...")
        result = run_install_cmd("composer update")
        if result is not None:
            logger.info("Composer dependencies updated successfully")
            return True
        else:
            logger.error("Composer installation failed")
            return False
    except Exception as e:
        logger.error(f"Composer installation error: {str(e)}")
        return False

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="npm Install"
)
def _install_npm_dependencies() -> bool:
    """Install npm dependencies with retry mechanism."""
    try:
        logger.info("Installing npm dependencies...")
        result = run_install_cmd("npm install --force")
        if result is not None:
            logger.info("npm dependencies installed successfully")
            return True
        else:
            logger.error("npm installation failed")
            return False
    except Exception as e:
        logger.error(f"npm installation error: {str(e)}")
        return False

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="pip Install"
)
def _install_python_dependencies() -> bool:
    """Install Python dependencies with retry mechanism."""
    try:
        logger.info("Installing Python dependencies...")
        
        # Check for different Python dependency files
        if Path("requirements.txt").exists():
            result = run_install_cmd("pip3 install -r requirements.txt")
        elif Path("Pipfile").exists():
            result = run_install_cmd("pipenv install")
        elif Path("pyproject.toml").exists():
            result = run_install_cmd("pip3 install -e .")
        else:
            logger.warning("No Python dependency file found")
            return False
        
        if result is not None:
            logger.info("Python dependencies installed successfully")
            return True
        else:
            logger.error("Python installation failed")
            return False
    except Exception as e:
        logger.error(f"Python installation error: {str(e)}")
        return False

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="Monorepo Install"
)
def _install_monorepo_dependencies() -> bool:
    """Install dependencies for monorepo projects."""
    try:
        terminal_ui.start_loading("Installing monorepo dependencies...")
        
        # Check for different monorepo tools
        if Path("lerna.json").exists():
            # Lerna monorepo
            terminal_ui.print_info("📦 Using Lerna for monorepo management")
            result = run_install_cmd("npx lerna bootstrap")
        elif Path("nx.json").exists():
            # Nx monorepo
            terminal_ui.print_info("📦 Using Nx for monorepo management")
            result = run_install_cmd("npm install")
        elif Path("pnpm-workspace.yaml").exists():
            # pnpm workspace
            terminal_ui.print_info("📦 Using pnpm workspace")
            result = run_install_cmd("pnpm install --recursive")
        else:
            # Standard workspace
            terminal_ui.print_info("📦 Using standard workspace")
            result = run_install_cmd("npm install")
        
        terminal_ui.stop_loading("Monorepo dependencies installed successfully")
        
        if result is not None:
            logger.info("Monorepo dependencies installed successfully")
            return True
        else:
            logger.error("Monorepo installation failed")
            return False
    except Exception as e:
        logger.error(f"Monorepo installation error: {str(e)}")
        return False

@retry_operation(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    operation_name="Microservices Install"
)
def _install_microservices_dependencies() -> bool:
    """Install dependencies for microservices projects."""
    try:
        terminal_ui.start_loading("Installing microservices dependencies...")
        
        success_count = 0
        total_services = len(detected_microservices)
        
        for service in detected_microservices:
            service_path = Path(service)
            if service_path.exists() and service_path.is_dir():
                terminal_ui.print_info(f"📦 Installing dependencies for service: {service}")
                
                # Change to service directory
                if safe_chdir(service):
                    # Check for different project types in service
                    if Path("package.json").exists():
                        result = run_install_cmd("npm install")
                    elif Path("composer.json").exists():
                        result = run_install_cmd("composer install --no-interaction")
                    elif Path("requirements.txt").exists():
                        result = run_install_cmd("pip3 install -r requirements.txt")
                    else:
                        result = None
                    
                    # Return to root directory
                    safe_chdir("..")
                    
                    if result is not None:
                        success_count += 1
                        terminal_ui.print_success(f"✅ {service} dependencies installed")
                    else:
                        terminal_ui.print_warning(f"⚠️ {service} dependencies failed")
                else:
                    terminal_ui.print_warning(f"⚠️ Could not access service directory: {service}")
        
        terminal_ui.stop_loading(f"Microservices dependencies completed ({success_count}/{total_services} successful)")
        
        if success_count > 0:
            logger.info(f"Microservices dependencies installed successfully ({success_count}/{total_services})")
            return True
        else:
            logger.error("All microservices installations failed")
            return False
    except Exception as e:
        logger.error(f"Microservices installation error: {str(e)}")
        return False

def _log_installation_summary(installation_results: Dict[str, List[str]]):
    """Log a summary of installation results."""
    print("\n📊 Installation Summary:")
    
    if installation_results["success"]:
        print(f"✅ Successfully installed: {', '.join(installation_results['success'])}")
        logger.info(f"Successfully installed: {installation_results['success']}")
    
    if installation_results["failed"]:
        print(f"❌ Failed to install: {', '.join(installation_results['failed'])}")
        logger.error(f"Failed to install: {installation_results['failed']}")
    
    if installation_results["skipped"]:
        print(f"⏭️ Skipped: {', '.join(installation_results['skipped'])}")
        logger.warning(f"Skipped: {installation_results['skipped']}")

def check_dependency_health() -> Dict[str, bool]:
    """Check the health of installed dependencies."""
    health_status = {}
    
    try:
        # Check if node_modules exists for Node.js projects
        if get_has_package_json() and Path("node_modules").exists():
            health_status["node_modules"] = True
            logger.info("node_modules directory found")
        elif get_has_package_json():
            health_status["node_modules"] = False
            logger.warning("node_modules directory not found")
        
        # Check if vendor exists for PHP projects
        if get_has_composer_json() and Path("vendor").exists():
            health_status["vendor"] = True
            logger.info("vendor directory found")
        elif get_has_composer_json():
            health_status["vendor"] = False
            logger.warning("vendor directory not found")
        
        # Check if virtual environment exists for Python projects
        if get_has_python():
            venv_paths = [".venv", "venv", "env"]
            venv_found = any(Path(path).exists() for path in venv_paths)
            health_status["python_venv"] = venv_found
            if venv_found:
                logger.info("Python virtual environment found")
            else:
                logger.warning("Python virtual environment not found")
        
        return health_status
        
    except Exception as e:
        logger.error(f"Error checking dependency health: {str(e)}")
        return {}

def suggest_dependency_fixes(health_status: Dict[str, bool]) -> List[str]:
    """Suggest fixes for missing dependencies."""
    suggestions = []
    
    if health_status.get("node_modules") == False:
        suggestions.append("Run 'npm install' to install Node.js dependencies")
    
    if health_status.get("vendor") == False:
        suggestions.append("Run 'composer install' to install PHP dependencies")
    
    if health_status.get("python_venv") == False:
        suggestions.append("Create a virtual environment: 'python3 -m venv venv'")
    
    
    return suggestions
