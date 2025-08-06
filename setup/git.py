import os
import subprocess
from pathlib import Path
from typing import Optional
from utils.common import run_git_cmd, safe_chdir, validate_environment
from utils.logger import logger
from utils.error_handler import error_handler, DetailedError, ErrorCode
from utils.retry import retry_operation
from utils.terminal_ui import terminal_ui

def clone_repo():
    """Clone repository with enhanced error handling and logging."""
    terminal_ui.print_header("EXISTING PROJECT SETUP")
    terminal_ui.print_matrix_effect("INITIALIZING GIT OPERATIONS...")
        
    try:
        terminal_ui.print_step(1, "Repository Cloning")
        terminal_ui.print_scanning_effect("Analyzing repository configuration...")
        
        # Get cloning method
        terminal_ui.print_section("Repository Configuration")
        method = input("Choose method:\n1. SSH (Recommended & its one time process)\n2. HTTPS (Token required)\n👉 [1/2]: ")
        
        if method == "1":
            _setup_ssh_if_needed()
            terminal_ui.print_separator()
            repo_url = input("📘 Enter SSH Git URL (git@github.com:user/repo.git): ")
        else:
            repo_url = input("📘 Enter HTTPS Git URL: ")
        
        # Validate repository URL
        if not repo_url or not repo_url.strip():
            raise DetailedError(
                "Repository URL cannot be empty",
                ErrorCode.GIT_CLONE_FAILED,
                {"provided_url": repo_url}
            )
        
        print()
        folder_name = input("📁 Folder name (like: New_Project): ") or "New_Project"
        print()
        terminal_ui.start_loading(f"Cloning repository...")
        # Clone repository with retry mechanism
        clone_command = f"git clone {repo_url} {folder_name}"
        result = run_git_cmd(clone_command)
        
        # Stop loading animation with descriptive completion message
        terminal_ui.stop_loading(f"Repository cloned successfully to: {folder_name}")
        
        if result is not None:
            # terminal_ui.print_success(f"Repository cloned successfully to: {folder_name}")
            # logger.log_operation("Repository Cloning", "success", f"Cloned to {folder_name}")
            
            # Change to project directory
            if safe_chdir(folder_name):
                _handle_branch_switch()
            else:
                terminal_ui.print_error(f"Failed to change directory to {folder_name}")
                # logger.error(f"Failed to change directory to {folder_name}")
        else:
            raise DetailedError(
                f"Failed to clone repository: {repo_url}",
                ErrorCode.GIT_CLONE_FAILED,
                {"repository_url": repo_url, "folder_name": folder_name}
            )
            
    except DetailedError as e:
        terminal_ui.print_error(f"Repository cloning failed: {str(e)}")
        logger.log_operation("Repository Cloning", "failed", str(e))
        error_handler.log_and_handle_error(e, "Repository cloning")
        raise
    except Exception as e:
        terminal_ui.print_error(f"Repository cloning failed: {str(e)}")
        logger.log_operation("Repository Cloning", "failed", str(e))
        error_handler.log_and_handle_error(e, "Repository cloning")
        raise


def _setup_ssh_if_needed():
    """Setup SSH key if not configured with enhanced error handling."""
    terminal_ui.print_section("SSH Configuration")
    
    try:
        ssh_check = input("🤔 Have SSH configured? (y/n/c to check): ")
        
        if ssh_check.lower() == "c":
            # Check SSH configuration
            terminal_ui.start_loading("Checking SSH configuration with GitHub...")
            ssh_test = run_git_cmd("ssh -T git@github.com")
            terminal_ui.stop_loading("SSH configuration check completed")
            
            if ssh_test and "successfully authenticated" in ssh_test:
                terminal_ui.print_success("SSH is properly configured")
                # logger.info("SSH is properly configured")
                return
            else:
                terminal_ui.print_warning("SSH is not properly configured")
                # logger.warning("SSH is not properly configured")
                ssh_check = "n"
        
        if ssh_check.lower() == "n":
            terminal_ui.print_info("Setting up SSH key...")
            logger.info("Setting up SSH key...")
            
            email = input("📧 GitHub email: ")
            if not email or "@" not in email:
                raise DetailedError(
                    "Invalid email address provided",
                    ErrorCode.GIT_SSH_SETUP_FAILED,
                    {"provided_email": email}
                )
            
            # Generate SSH key
            terminal_ui.start_loading("Generating SSH key pair...")
            ssh_keygen_cmd = f"ssh-keygen -t ed25519 -C {email} -f ~/.ssh/id_ed25519 -N ''"
            result = run_git_cmd(ssh_keygen_cmd)
            terminal_ui.stop_loading("SSH key pair generated successfully")
            
            if result is not None:
                terminal_ui.print_success("SSH key generated successfully")
                
                # Add to SSH agent
                terminal_ui.start_loading("Adding SSH key to agent...")
                ssh_add_cmd = "ssh-add ~/.ssh/id_ed25519"
                run_git_cmd(ssh_add_cmd)
                terminal_ui.stop_loading("SSH key added to agent successfully")
                
                # Display public key
                pub_key = run_git_cmd("cat ~/.ssh/id_ed25519.pub")
                if pub_key:
                    terminal_ui.print_info("🔐 Key generated at ~/.ssh/id_ed25519.pub")
                    terminal_ui.print_info("📋 Public key (add this to GitHub):")
                    print(pub_key)
                    terminal_ui.print_warning("Please add this key to your GitHub account before continuing!")
                    
                    input("Press Enter after adding the key to GitHub...")
                    
                    # Test SSH connection
                    terminal_ui.start_loading("Testing SSH connection to GitHub...")
                    ssh_test = run_git_cmd("ssh -T git@github.com")
                    terminal_ui.stop_loading("SSH connection test completed")
                    
                    if ssh_test and "successfully authenticated" in ssh_test:
                        terminal_ui.print_success("SSH authentication successful!")
                    else:
                        raise DetailedError(
                            "SSH authentication failed after key setup",
                            ErrorCode.GIT_SSH_SETUP_FAILED,
                            {"ssh_test_output": ssh_test}
                        )
                else:
                    raise DetailedError(
                        "Failed to read SSH public key",
                        ErrorCode.GIT_SSH_SETUP_FAILED
                    )
            else:
                raise DetailedError(
                    "Failed to generate SSH key",
                    ErrorCode.GIT_SSH_SETUP_FAILED
                )
        else:
            terminal_ui.print_info("SSH setup skipped by user")
            # logger.info("SSH setup skipped by user")
            
    except DetailedError as e:
        terminal_ui.print_error(f"SSH setup failed: {str(e)}")
        error_handler.log_and_handle_error(e, "SSH setup")
        raise
    except Exception as e:
        terminal_ui.print_error(f"SSH setup failed: {str(e)}")
        error_handler.log_and_handle_error(e, "SSH setup")
        raise

def _handle_branch_switch():
    """Switch Git branch if requested with enhanced error handling."""
    terminal_ui.print_section("Branch Management")
    
    try:
        # Get available branches
        terminal_ui.start_loading("Fetching available branches from remote...")
        branches = run_git_cmd("git branch -r | sed 's/origin\\///' | grep -v 'HEAD'")
        terminal_ui.stop_loading("Branch list fetched successfully")
        
        if branches:
            print("🌿 Remote branches:")
            print(branches)
            
            switch_branch = input("🔄 Switch branch? (y/n): ").lower()
            
            if switch_branch == "y":
                branch = input("✏️ Branch name: ")
                print()
                if branch and branch.strip():
                    # Fetch latest changes
                    terminal_ui.start_loading("Fetching latest changes from remote...")
                    run_git_cmd("git fetch origin")
                    terminal_ui.stop_loading("Latest changes fetched successfully")
                    print()
                    # Checkout branch
                    terminal_ui.start_loading(f"Switching to branch: {branch}")
                    checkout_cmd = f"git checkout -b {branch} origin/{branch}"
                    result = run_git_cmd(checkout_cmd)
                    terminal_ui.stop_loading(f"Successfully switched to branch: {branch}")
                    
                    if result is not None:
                        # terminal_ui.print_success(f"Switched to branch: {branch}")
                        print()
                    else:
                        raise DetailedError(
                            f"Failed to switch to branch: {branch}",
                            ErrorCode.GIT_BRANCH_SWITCH_FAILED,
                            {"branch_name": branch}
                        )
                else:
                    terminal_ui.print_warning("No branch name provided, skipping branch switch")
            else:
                terminal_ui.print_info("Branch switch skipped by user")
        else:
            terminal_ui.print_info("No remote branches found")
            
    except DetailedError as e:
        terminal_ui.print_error(f"Branch switching failed: {str(e)}")
        error_handler.log_and_handle_error(e, "Branch switching")
        raise
    except Exception as e:
        terminal_ui.print_error(f"Branch switching failed: {str(e)}")
        error_handler.log_and_handle_error(e, "Branch switching")
        raise

def validate_repository_url(url: str) -> bool:
    """
    Validate repository URL format.
    
    Args:
        url: Repository URL to validate
    
    Returns:
        True if URL is valid, False otherwise
    """
    if not url or not url.strip():
        return False
    
    # Check for common Git URL patterns
    valid_patterns = [
        "git@github.com:",
        "https://github.com/",
        "https://gitlab.com/",
        "https://bitbucket.org/",
        "git@gitlab.com:",
        "git@bitbucket.org:"
    ]
    
    return any(url.startswith(pattern) for pattern in valid_patterns)

def get_repository_info() -> dict:
    """
    Get information about the current repository.
    
    Returns:
        Dictionary with repository information
    """
    try:
        info = {}
        
        # Get current branch
        branch = run_git_cmd("git branch --show-current")
        if branch:
            info["current_branch"] = branch
        
        # Get remote URL
        remote_url = run_git_cmd("git config --get remote.origin.url")
        if remote_url:
            info["remote_url"] = remote_url
        
        # Get commit hash
        commit_hash = run_git_cmd("git rev-parse HEAD")
        if commit_hash:
            info["commit_hash"] = commit_hash[:8]  # Short hash
        
        # Get last commit message
        last_commit = run_git_cmd("git log -1 --pretty=format:'%s'")
        if last_commit:
            info["last_commit"] = last_commit
        
        return info
        
    except Exception as e:
        logger.error(f"Failed to get repository info: {str(e)}")
        return {}
