import sys
import os
from pathlib import Path
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.common import validate_environment, get_system_info
from setup.git import clone_repo
from setup.project_detection import project_detection, get_project_summary
from setup.dependencies import install_dependencies, check_dependency_health, suggest_dependency_fixes
from utils.terminal_ui import terminal_ui

def print_header():
    """Print the application header."""
    terminal_ui.print_header("Developer Project Tool (v1.0)")

def print_menu():
    """Print the main menu."""
    terminal_ui.print_section("Available Options")
    print("1. New Project Setup")
    print("2. Existing Project Setup")
    print("3. System Health Check")
    print("4. View Logs")
    print("5. Exit")
    print()

def system_health_check():
    """Perform a comprehensive system health check."""
    terminal_ui.print_header("System Health Check")
    logger.log_operation("System Health Check", "started")
    
    try:
        terminal_ui.print_info("Performing comprehensive system health check...")
        
        # Get system information
        system_info = get_system_info()
        logger.info(f"System info: {system_info}")
        
        # Validate environment
        tools = validate_environment()
        
        # Check disk space
        from utils.error_handler import ErrorRecovery
        disk_ok, disk_info = ErrorRecovery.check_disk_space()
        terminal_ui.print_info(f"💾 Disk Space: {disk_info}")
        
        # Check network connectivity
        network_ok = ErrorRecovery.check_network_connectivity()
        network_status = "✅ Connected" if network_ok else "❌ Not Connected"
        terminal_ui.print_info(f"🌐 Network: {network_status}")
        
        # Check project health if in a project directory
        if Path("package.json").exists() or Path("composer.json").exists() or Path("requirements.txt").exists():
            terminal_ui.print_section("Project Health")
            
            # Check dependency health
            dep_health = check_dependency_health()
            for component, healthy in dep_health.items():
                status = "✅ Healthy" if healthy else "❌ Issues"
                terminal_ui.print_info(f"   {component}: {status}")
            
        logger.log_operation("System Health Check", "success")
        terminal_ui.print_success("Health check completed!")
        
    except Exception as e:
        logger.log_operation("System Health Check", "failed", str(e))
        error_handler.log_and_handle_error(e, "System health check")
        terminal_ui.print_error(f"Health check failed: {str(e)}")

def view_logs():
    """Display recent logs to the user."""
    try:
        log_file = Path("logs/auto-setup.log")
        if log_file.exists():
            print("\n📋 Recent Logs:")
            print("─" * 50)
            
            # Read last 20 lines of the log file
            with open(log_file, 'r') as f:
                lines = f.readlines()
                for line in lines[-20:]:
                    print(line.strip())
            
            print("─" * 50)
            print(f"📁 Full logs available at: {log_file.absolute()}")
        else:
            print("📝 No logsss found yet.")
            
    except Exception as e:
        logger.error(f"Error reading logs: {str(e)}")
        print(f"❌ Error reading logs: {str(e)}")

def handle_existing_project():
    """Handle existing project setup with enhanced error handling."""
    
    try:
        # Step 1: Clone repository
        # logger.info("Step 1: Cloning repository")
        clone_repo()
        
        # Step 2: Detect project type
        logger.info("Step 2: Detecting project type")
        project_detection()
        
        # Step 3: Install dependencies
        logger.info("Step 3: Installing dependencies")
        install_dependencies()
        
        # Step 5: Final health check
        logger.info("Step 5: Performing final health check")
        final_health_check()
        
        logger.log_operation("Project Setup", "success")
        print("\n🎉 Setup complete! Your project is ready to use.")
        
        # Show project summary
        project_summary = get_project_summary()
        if project_summary:
            print("\n📊 Project Summary:")
            print(f"   Type: {', '.join(project_summary['project_type'])}")
            if project_summary.get('warnings'):
                print(f"   ⚠️ Warnings: {len(project_summary['warnings'])}")
                for warning in project_summary['warnings']:
                    print(f"      - {warning}")
        
    except DetailedError as e:
        logger.log_operation("Project Setup", "failed", str(e))
        print(f"\n❌ Setup failed: {str(e)}")
        print(f"💡 Error Code: {e.error_code}")
        print("💡 Possible solutions:")
        for solution in e.solutions:
            print(f"   - {solution}")
        
        # Suggest recovery actions
        recovery_action = error_handler.suggest_recovery_action(e.error_code)
        print(f"\n🔄 Recovery Action: {recovery_action}")
        
    except Exception as e:
        logger.log_operation("Project Setup", "failed", str(e))
        error_handler.log_and_handle_error(e, "Project setup")
        print(f"\n❌ Unexpected error during setup: {str(e)}")

def final_health_check():
    """Perform a final health check after setup."""
    try:
        print("\n🔍 Performing Final Health Check...")
        
        # Check dependency health
        dep_health = check_dependency_health()
        if dep_health:
            print("📦 Dependency Status:")
            for component, healthy in dep_health.items():
                status = "✅ OK" if healthy else "❌ Issues"
                print(f"   {component}: {status}")
        
        # Suggest fixes if needed
        fixes = suggest_dependency_fixes(dep_health)
        if fixes:
            print("\n💡 Suggested fixes:")
            for fix in fixes:
                print(f"   - {fix}")
        
        print("✅ Health check completed!")
        
    except Exception as e:
        logger.error(f"Error during final health check: {str(e)}")
        print(f"⚠️ Health check failed: {str(e)}")

def main():
    """Main application entry point with enhanced error handling."""
    try:
        # Initialize logging
        logger.info("🚀 Starting Developer Project Tool v2.0")
        
        # Print header
        print_header()
        
        # Main application loop
        while True:
            print_menu()
            
            try:
                choice = input("👉 Select option (1-5): ").strip()
                
                if choice == "1":
                    print("\n🆕 New Project Setup - Coming Soon!")
                    print("This feature will be available in the next version.")
                    
                elif choice == "2":
                    handle_existing_project()
                    
                elif choice == "3":
                    system_health_check()
                    
                elif choice == "4":
                    view_logs()
                    
                elif choice == "5":
                    print("\n👋 Goodbye! Thanks for using Developer Project Tool.")
                    logger.info("Application exited by user")
                    break
                    
                else:
                    print("❌ Invalid option. Please select 1-5.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Application interrupted by user.")
                logger.info("Application interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {str(e)}")
                print(f"❌ Unexpected error: {str(e)}")
        
    except Exception as e:
        logger.critical(f"Critical error in main application: {str(e)}", exc_info=e)
        print(f"💥 Critical error: {str(e)}")
        print("Please check the logs for more details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
