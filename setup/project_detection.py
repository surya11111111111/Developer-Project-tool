import json
import subprocess
from pathlib import Path
from typing import Dict, Optional, Tuple, Any, List
from utils.common import run_cmd, validate_environment
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.terminal_ui import terminal_ui


# Global variables
has_package_json = False
has_composer_json = False
has_python = False
required_node_version = None
required_php_version = None
required_python_version = None
current_node_version = None
current_php_version = None
current_python_version = None
detected_frameworks = []
detected_build_tools = []
detected_monorepo = False
detected_microservices = []
environment_tools = None  # Global variable for environment validation
project_root_path = None  # Path to the actual project root

def project_detection():
    """Enhanced project detection with optimized environment validation."""
    global has_package_json, has_composer_json, has_python
    global required_node_version, required_php_version, required_python_version
    global current_node_version, current_php_version, current_python_version
    global detected_frameworks, detected_build_tools, detected_monorepo, detected_microservices
    global environment_tools

    terminal_ui.print_header("PROJECT ANALYSIS")
    logger.log_operation("Project Detection", "started")
    
    try:
        # Validate environment once and store globally
        if environment_tools is None:
            environment_tools = validate_environment()
        
        # Enhanced file detection
        terminal_ui.start_loading("Scanning project structure...")
        _detect_project_files()
        _detect_frameworks()
        _detect_build_tools()
        terminal_ui.stop_loading("Project structure analyzed")
        
        # Version detection
        _detect_versions()
        
        # Check system versions
        _check_system_versions()
        
        # Print concise project summary
        _print_concise_summary()
        
        logger.log_operation("Project Detection", "success")
        
    except DetailedError as e:
        logger.log_operation("Project Detection", "failed", str(e))
        error_handler.log_and_handle_error(e, "Project detection")
        raise
    except Exception as e:
        logger.log_operation("Project Detection", "failed", str(e))
        error_handler.log_and_handle_error(e, "Project detection")
        raise

def _find_project_file(filename):
    """Helper function to find a file in current directory or subdirectories."""
    # Check current directory first
    if Path(filename).exists():
        return Path(filename)
    # Check subdirectories
    for subdir in Path(".").iterdir():
        if subdir.is_dir() and Path(subdir / filename).exists():
            return Path(subdir / filename)
    return None

def _detect_project_files():
    """Detect project files and set global flags."""
    global has_package_json, has_composer_json, has_python, project_root_path
    
    # Search for files in current directory and subdirectories
    def find_file(filename):
        # Check current directory first
        if Path(filename).exists():
            return Path(filename)
        # Check subdirectories
        for subdir in Path(".").iterdir():
            if subdir.is_dir() and Path(subdir / filename).exists():
                return Path(subdir / filename)
        return None
    
    package_json_path = _find_project_file("package.json")
    composer_json_path = _find_project_file("composer.json")
    
    has_package_json = package_json_path is not None
    has_composer_json = composer_json_path is not None
    has_python = any(Path(f).exists() for f in ["requirements.txt", "pyproject.toml", "Pipfile"])
    
    # Determine project root path
    if package_json_path:
        project_root_path = package_json_path.parent
    elif composer_json_path:
        project_root_path = composer_json_path.parent
    else:
        project_root_path = Path(".")
    
    # Log the found paths for debugging
    if has_package_json:
        logger.info(f"Found package.json at: {package_json_path}")
    if has_composer_json:
        logger.info(f"Found composer.json at: {composer_json_path}")
    logger.info(f"Project root path: {project_root_path}")

def _detect_versions():
    """Detect required versions from project files."""
    global required_node_version, required_php_version, required_python_version
    
    # Find the actual file paths
    def find_file(filename):
        if Path(filename).exists():
            return Path(filename)
        for subdir in Path(".").iterdir():
            if subdir.is_dir() and Path(subdir / filename).exists():
                return Path(subdir / filename)
        return None
    
    if has_package_json:
        package_json_path = find_file("package.json")
        if package_json_path:
            required_node_version = parse_version_file(str(package_json_path), "node")
        if not required_node_version and Path(".nvmrc").exists():
            try:
                with open(".nvmrc") as nvm_file:
                    required_node_version = nvm_file.read().strip()
            except IOError as e:
                logger.error(f"Error reading .nvmrc: {e}")

    if has_composer_json:
        composer_json_path = find_file("composer.json")
        if composer_json_path:
            required_php_version = parse_version_file(str(composer_json_path), "php")

    if has_python and Path("pyproject.toml").exists():
        try:
            with open("pyproject.toml") as f:
                for line in f:
                    if "python" in line and "=" in line:
                        required_python_version = line.split("=")[1].strip().strip('"\'')
                        break
        except IOError as e:
            logger.error(f"Error reading pyproject.toml: {e}")

def _check_system_versions():
    """Check installed versions vs required versions."""
    logger.log_operation("System Version Check", "started")
    
    version_issues = []
    
    if has_package_json:
        current_node_version = run_cmd("node -v")
        if current_node_version:    
            if required_node_version and not _version_match(required_node_version, current_node_version):
                version_issues.append(f"Node.js: Required {required_node_version}, Found {current_node_version}")
    
    if has_composer_json:
        current_php_version = run_cmd("php -v")
        if current_php_version:
            version = current_php_version.splitlines()[0].split()[1]
            if required_php_version and not _version_match(required_php_version, version):
                version_issues.append(f"PHP: Required {required_php_version}, Found {version}")
    
    if has_python:
        current_python_version = run_cmd("python3 --version")
        if current_python_version:
            if required_python_version and required_python_version not in current_python_version:
                version_issues.append(f"Python: Required {required_python_version}, Found {current_python_version}")
    
    if version_issues:
        terminal_ui.print_warning("⚠️ Version Mismatches:")
        for issue in version_issues:
            print(f"   - {issue}")
    
    logger.log_operation("System Version Check", "success")

def _print_concise_summary():
    """Print a concise and user-friendly project summary."""
    terminal_ui.print_section("SUMMARY")
    
    # Project type
    project_types = []
    if has_package_json: project_types.append("Node.js")
    if has_composer_json: project_types.append("PHP")
    if has_python: project_types.append("Python")
    
    if project_types:
        terminal_ui.print_info(f"Project Type: {', '.join(project_types)}")
    
    # Frameworks and tools
    if detected_frameworks:
        terminal_ui.print_info(f"Frameworks: {', '.join(detected_frameworks)}")
    if detected_build_tools:
        terminal_ui.print_info(f"Build Tools: {', '.join(detected_build_tools)}")
    
    # Architecture
    if detected_monorepo:
        terminal_ui.print_info("Architecture: Monorepo")
    elif detected_microservices:
        terminal_ui.print_info(f"Architecture: Microservices ({len(detected_microservices)} services)")
    
    terminal_ui.print_separator()

def _version_match(required: str, current: str) -> bool:
    """Check if version matches with enhanced logic."""
    # Remove 'v' prefix if present
    current = current.replace('v', '')
    required = required.replace('v', '')
    
    # Check for version operators
    if any(op in required for op in ["^", "~", ">", "<", ">=", "<="]):
        # For now, just check if the major version matches
        required_major = required.replace("^", "").replace("~", "").replace(">", "").replace("<", "").replace(">=", "").replace("<=", "").split(".")[0]
        current_major = current.split(".")[0]
        return required_major == current_major
    else:
        return required in current

def _suggest_version_fix(tool: str, required: str, current: str):
    """Suggest fixes for version mismatches."""
    suggestions = {
        "node": [
            f"Install Node.js {required}: nvm install {required}",
            f"Switch to Node.js {required}: nvm use {required}",
            "Or use nvm to manage Node.js versions"
        ],
        "php": [
            f"Install PHP {required} using your package manager",
            "Use phpbrew to manage PHP versions",
            "Or update your PHP installation"
        ],
        "python": [
            f"Install Python {required} using pyenv",
            f"Create virtual environment with Python {required}",
            "Or update your Python installation"
        ]
    }
    
    logger.warning(f"Version mismatch for {tool}: required={required}, current={current}")
    print(f"💡 Suggestions for {tool}:")
    for suggestion in suggestions.get(tool, ["Update the tool version"]):
        print(f"   - {suggestion}")

def parse_version_file(file_path: str, version_key: str) -> Optional[str]:
    """Parse version from JSON file with enhanced error handling."""
    try:
        with open(file_path) as f:
            data = json.load(f)
            version = data.get("engines", {}).get(version_key) or data.get("require", {}).get(version_key)
            logger.debug(f"Parsed {version_key} version from {file_path}: {version}")
            return version
    except (json.JSONDecodeError, IOError) as e:
        logger.error(f"Error reading {file_path}: {e}")
        return None

def get_project_summary() -> Dict[str, Any]:
    """Get a comprehensive summary of the detected project."""
    summary = {
        "project_type": [],
        "frameworks": detected_frameworks,
        "build_tools": detected_build_tools,
        "version_requirements": {},
        "current_versions": {},
        "warnings": []
    }
    
    if has_package_json:
        summary["project_type"].append("Node.js")
        if required_node_version:
            summary["version_requirements"]["node"] = required_node_version
        if current_node_version:
            summary["current_versions"]["node"] = current_node_version
    
    if has_composer_json:
        summary["project_type"].append("PHP")
        if required_php_version:
            summary["version_requirements"]["php"] = required_php_version
        if current_php_version:
            summary["current_versions"]["php"] = current_php_version
    
    if has_python:
        summary["project_type"].append("Python")
        if required_python_version:
            summary["version_requirements"]["python"] = required_python_version
        if current_python_version:
            summary["current_versions"]["python"] = current_python_version
    
    # Set architecture
    if detected_monorepo:
        summary["architecture"] = "monorepo"
    elif detected_microservices:
        summary["architecture"] = "microservices"
    
    # Check for version mismatches
    for tool, required in summary["version_requirements"].items():
        current = summary["current_versions"].get(tool)
        if current and not _version_match(required, current):
            summary["warnings"].append(f"Version mismatch for {tool}: required={required}, current={current}")
    
    return summary

def _detect_frameworks():
    """Detect popular frameworks and libraries."""
    global detected_frameworks
    
    try:
        if has_package_json:
            try:
                # Find the actual package.json path
                package_json_path = None
                if Path("package.json").exists():
                    package_json_path = Path("package.json")
                else:
                    for subdir in Path(".").iterdir():
                        if subdir.is_dir() and Path(subdir / "package.json").exists():
                            package_json_path = Path(subdir / "package.json")
                            break
                
                if package_json_path:
                    with open(package_json_path) as f:
                        data = json.load(f)
                        dependencies = data.get("dependencies", {})
                        dev_dependencies = data.get("devDependencies", {})
                        all_deps = {**dependencies, **dev_dependencies}
                    
                    # Frontend frameworks
                    if "react" in all_deps:
                        detected_frameworks.append("React")
                    if "vue" in all_deps:
                        detected_frameworks.append("Vue.js")
                    if "@angular/core" in all_deps:
                        detected_frameworks.append("Angular")
                    if "next" in all_deps:
                        detected_frameworks.append("Next.js")
                    if "nuxt" in all_deps:
                        detected_frameworks.append("Nuxt.js")
                    if "svelte" in all_deps:
                        detected_frameworks.append("Svelte")
                    if "gatsby" in all_deps:
                        detected_frameworks.append("Gatsby")
                    
                    # Backend frameworks
                    if "express" in all_deps:
                        detected_frameworks.append("Express.js")
                    if "koa" in all_deps:
                        detected_frameworks.append("Koa.js")
                    if "fastify" in all_deps:
                        detected_frameworks.append("Fastify")
                    if "nest" in all_deps:
                        detected_frameworks.append("NestJS")
                    
                    # Mobile frameworks
                    if "react-native" in all_deps:
                        detected_frameworks.append("React Native")
                    if "expo" in all_deps:
                        detected_frameworks.append("Expo")
                    
            except Exception as e:
                logger.error(f"Error reading package.json for framework detection: {e}")
        
        if has_composer_json:
            try:
                # Find the actual composer.json path
                composer_json_path = None
                if Path("composer.json").exists():
                    composer_json_path = Path("composer.json")
                else:
                    for subdir in Path(".").iterdir():
                        if subdir.is_dir() and Path(subdir / "composer.json").exists():
                            composer_json_path = Path(subdir / "composer.json")
                            break
                
                if composer_json_path:
                    with open(composer_json_path) as f:
                        data = json.load(f)
                        require = data.get("require", {})
                    
                    # PHP frameworks
                    if "laravel/framework" in require:
                        detected_frameworks.append("Laravel")
                    if "symfony/symfony" in require:
                        detected_frameworks.append("Symfony")
                    if "slim/slim" in require:
                        detected_frameworks.append("Slim")
                    if "silex/silex" in require:
                        detected_frameworks.append("Silex")
                    if "codeigniter/framework" in require:
                        detected_frameworks.append("CodeIgniter")
                    
            except Exception as e:
                logger.error(f"Error reading composer.json for framework detection: {e}")
        
        if has_python:
            # Check for Python frameworks
            python_files = ["requirements.txt", "pyproject.toml", "Pipfile"]
            for file in python_files:
                if Path(file).exists():
                    try:
                        with open(file) as f:
                            content = f.read().lower()
                            if "django" in content:
                                detected_frameworks.append("Django")
                            if "flask" in content:
                                detected_frameworks.append("Flask")
                            if "fastapi" in content:
                                detected_frameworks.append("FastAPI")
                            if "tornado" in content:
                                detected_frameworks.append("Tornado")
                            if "aiohttp" in content:
                                detected_frameworks.append("aiohttp")
                    except Exception as e:
                        logger.error(f"Error reading {file} for framework detection: {e}")
        
        if detected_frameworks:
            logger.info(f"Detected frameworks: {', '.join(detected_frameworks)}")
            
    except Exception as e:
        logger.error(f"Error detecting frameworks: {e}")

def _detect_build_tools():
    """Detect build tools and bundlers."""
    global detected_build_tools
    
    try:
        if has_package_json:
            try:
                # Find the actual package.json path
                package_json_path = None
                if Path("package.json").exists():
                    package_json_path = Path("package.json")
                else:
                    for subdir in Path(".").iterdir():
                        if subdir.is_dir() and Path(subdir / "package.json").exists():
                            package_json_path = Path(subdir / "package.json")
                            break
                
                if package_json_path:
                    with open(package_json_path) as f:
                        data = json.load(f)
                        dev_dependencies = data.get("devDependencies", {})
                    
                    # Build tools
                    if "webpack" in dev_dependencies:
                        detected_build_tools.append("Webpack")
                    if "vite" in dev_dependencies:
                        detected_build_tools.append("Vite")
                    if "parcel" in dev_dependencies:
                        detected_build_tools.append("Parcel")
                    if "rollup" in dev_dependencies:
                        detected_build_tools.append("Rollup")
                    if "esbuild" in dev_dependencies:
                        detected_build_tools.append("esbuild")
                    if "swc" in dev_dependencies:
                        detected_build_tools.append("SWC")
                    
                    # Task runners
                    if "gulp" in dev_dependencies:
                        detected_build_tools.append("Gulp")
                    if "grunt" in dev_dependencies:
                        detected_build_tools.append("Grunt")
                    
            except Exception as e:
                logger.error(f"Error reading package.json for build tool detection: {e}")
        
        # Check for standalone build tool configs
        build_configs = [
            "webpack.config.js", "vite.config.js", "rollup.config.js",
            "gulpfile.js", "gruntfile.js", "esbuild.config.js",
            "parcel.config.js", "swc.config.js"
        ]
        
        for config in build_configs:
            if Path(config).exists():
                tool_name = config.replace(".config.js", "").replace("file.js", "").title()
                if tool_name not in detected_build_tools:
                    detected_build_tools.append(tool_name)
        
        if detected_build_tools:
            logger.info(f"Detected build tools: {', '.join(detected_build_tools)}")
            
    except Exception as e:
        logger.error(f"Error detecting build tools: {e}")

def get_environment_tools():
    global environment_tools
    return environment_tools

def get_project_root_path():
    global project_root_path
    return project_root_path

def get_has_package_json():
    global has_package_json
    return has_package_json

def get_has_composer_json():
    global has_composer_json
    return has_composer_json

def get_has_python():
    global has_python
    return has_python