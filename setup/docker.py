from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from utils.common import run_cmd, validate_environment
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.retry import retry_operation

def setup_docker():
    """Setup Docker environment with enhanced error handling and logging."""
    logger.log_operation("Docker Setup", "started")
    
    try:
        # Validate environment first
        tools = validate_environment()
        
        if not Path("docker-compose.yml").exists():
            logger.warning("docker-compose.yml not found")
            print("⚠️ docker-compose.yml not found")
            return False

        if not tools.get("docker", False):
            raise DetailedError(
                "Docker is not installed or not in PATH",
                ErrorCode.DOCKER_NOT_INSTALLED,
                {"tool": "docker"}
            )

        if input("🚀 Proceed with Docker? (yes/no): ").lower() not in ["y", "yes"]:
            logger.info("Docker setup skipped by user")
            print("❌ Docker setup skipped")
            return False

        logger.info("Starting Docker setup...")
        print("🔧 Starting Docker...")
        
        # Start Docker containers
        if _start_docker_containers():
            # Install dependencies in containers if needed
            _install_container_dependencies()
            logger.log_operation("Docker Setup", "success")
            return True
        else:
            logger.log_operation("Docker Setup", "failed")
            return False
            
    except DetailedError as e:
        logger.log_operation("Docker Setup", "failed", str(e))
        error_handler.log_and_handle_error(e, "Docker setup")
        raise
    except Exception as e:
        logger.log_operation("Docker Setup", "failed", str(e))
        error_handler.log_and_handle_error(e, "Docker setup")
        raise

@retry_operation(
    max_attempts=3,
    base_delay=2.0,
    max_delay=10.0,
    operation_name="Docker Compose Up"
)
def _start_docker_containers() -> bool:
    """Start Docker containers with retry mechanism."""
    try:
        logger.info("Starting Docker containers...")
        result = run_cmd("docker-compose up -d")
        
        if result is not None:
            logger.info("Docker containers started successfully")
            return True
        else:
            logger.error("Failed to start Docker containers")
            return False
    except Exception as e:
        logger.error(f"Docker container startup error: {str(e)}")
        return False

def _install_container_dependencies() -> bool:
    """Install dependencies inside Docker containers."""
    try:
        logger.info("Installing dependencies in containers...")
        
        # Get running containers
        containers = run_cmd("docker-compose ps --services")
        if not containers:
            logger.warning("No running containers found")
            return False
        
        container_list = containers.strip().split('\n')
        logger.info(f"Found containers: {container_list}")
        
        # Try to install Python dependencies in the first container
        if container_list:
            primary_container = container_list[0]
            logger.info(f"Installing dependencies in container: {primary_container}")
            
            # Check if requirements.txt exists in the project
            if Path("requirements.txt").exists():
                install_cmd = f"docker-compose exec {primary_container} pip install -r requirements.txt"
                result = run_cmd(install_cmd)
                
                if result is not None:
                    logger.info("Dependencies installed successfully in container")
                    return True
                else:
                    logger.warning("Failed to install dependencies in container")
                    return False
            else:
                logger.info("No requirements.txt found, skipping container dependency installation")
                return True
        else:
            logger.warning("Could not detect container")
            return False
            
    except Exception as e:
        logger.error(f"Error installing container dependencies: {str(e)}")
        return False

def check_docker_health() -> Dict[str, Any]:
    """Check the health of Docker containers and services."""
    health_status = {
        "docker_available": False,
        "containers_running": False,
        "container_count": 0,
        "services": [],
        "warnings": []
    }
    
    try:
        # Check if Docker is available
        tools = validate_environment()
        health_status["docker_available"] = tools.get("docker", False)
        
        if not health_status["docker_available"]:
            health_status["warnings"].append("Docker is not installed or not in PATH")
            return health_status
        
        # Check if docker-compose.yml exists
        if not Path("docker-compose.yml").exists():
            health_status["warnings"].append("docker-compose.yml not found")
            return health_status
        
        # Get running containers
        containers = run_cmd("docker-compose ps --services")
        if containers:
            service_list = containers.strip().split('\n')
            health_status["services"] = service_list
            health_status["container_count"] = len(service_list)
            health_status["containers_running"] = len(service_list) > 0
            
            logger.info(f"Found {len(service_list)} Docker services: {service_list}")
        else:
            health_status["warnings"].append("No Docker containers running")
        
        return health_status
        
    except Exception as e:
        logger.error(f"Error checking Docker health: {str(e)}")
        health_status["warnings"].append(f"Error checking Docker health: {str(e)}")
        return health_status

def get_docker_logs(container_name: Optional[str] = None) -> str:
    """Get Docker container logs."""
    try:
        if container_name:
            log_cmd = f"docker-compose logs {container_name}"
        else:
            log_cmd = "docker-compose logs"
        
        logs = run_cmd(log_cmd)
        if logs:
            logger.info(f"Retrieved logs for container: {container_name or 'all'}")
            return logs
        else:
            logger.warning("No logs found")
            return "No logs available"
            
    except Exception as e:
        logger.error(f"Error getting Docker logs: {str(e)}")
        return f"Error retrieving logs: {str(e)}"

def restart_docker_containers() -> bool:
    """Restart Docker containers."""
    try:
        logger.info("Restarting Docker containers...")
        
        # Stop containers
        stop_result = run_cmd("docker-compose down")
        if stop_result is None:
            logger.error("Failed to stop Docker containers")
            return False
        
        # Start containers
        start_result = run_cmd("docker-compose up -d")
        if start_result is not None:
            logger.info("Docker containers restarted successfully")
            return True
        else:
            logger.error("Failed to restart Docker containers")
            return False
            
    except Exception as e:
        logger.error(f"Error restarting Docker containers: {str(e)}")
        return False

def cleanup_docker_resources() -> bool:
    """Clean up Docker resources (containers, images, volumes)."""
    try:
        logger.info("Cleaning up Docker resources...")
        
        # Stop and remove containers
        run_cmd("docker-compose down")
        
        # Remove unused images
        run_cmd("docker image prune -f")
        
        # Remove unused volumes
        run_cmd("docker volume prune -f")
        
        logger.info("Docker resources cleaned up successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error cleaning up Docker resources: {str(e)}")
        return False

def validate_docker_config() -> Dict[str, Any]:
    """Validate Docker configuration files."""
    validation_result = {
        "valid": True,
        "warnings": [],
        "errors": []
    }
    
    try:
        # Check for docker-compose.yml
        if Path("docker-compose.yml").exists():
            # Basic validation of docker-compose.yml
            try:
                import yaml
                with open("docker-compose.yml") as f:
                    yaml.safe_load(f)
                logger.info("docker-compose.yml is valid")
            except Exception as e:
                validation_result["valid"] = False
                validation_result["errors"].append(f"Invalid docker-compose.yml: {str(e)}")
                logger.error(f"Invalid docker-compose.yml: {str(e)}")
        else:
            validation_result["warnings"].append("docker-compose.yml not found")
        
        # Check for Dockerfile
        if Path("Dockerfile").exists():
            logger.info("Dockerfile found")
        else:
            validation_result["warnings"].append("Dockerfile not found")
        
        # Check for .dockerignore
        if Path(".dockerignore").exists():
            logger.info(".dockerignore found")
        else:
            validation_result["warnings"].append(".dockerignore not found (recommended)")
        
        return validation_result
        
    except Exception as e:
        logger.error(f"Error validating Docker config: {str(e)}")
        validation_result["valid"] = False
        validation_result["errors"].append(f"Validation error: {str(e)}")
        return validation_result
