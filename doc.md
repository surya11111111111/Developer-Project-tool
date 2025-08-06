Project Setup Tool Documentation

Version: 1.0
Purpose: Automate project setup for Node.js/Python/PHP/Docker projects.


project-root/
├── main.py                 # Entry point
├── setup/                  # Core setup logic
│   ├── __init__.py         # Package exports
│   ├── project_type.py     # Tech stack detection
│   ├── dependencies.py     # Dependency installation
│   ├── git.py              # Git operations
│   └── docker.py           # Docker management
├── utils/                  # Shared utilities
│   ├── __init__.py         # Package exports
│   └── common.py           # Core utilities
└── templates/              # (Optional) Template files




📜 File Descriptions
1. `main.py

Role: Orchestrates the workflow.
Key Functions:

    print_header(): Shows the tool banner.

    Workflow:
    if choice == "2":  # Existing project
        clone_repo()           # From setup/git.py
        detect_project_type()  # From setup/project_detection.py
        install_dependencies() # From setup/dependencies.py

2. setup/ Files
File	Purpose	Key Functions
a.  __init__.py	Exports modules	__all__ = ['detect_project_type', ...]
b.  project_type.py	Detects tech stack	detect_project_type(), _check_system_versions()
c.  dependencies.py	Installs packages	install_dependencies() (npm/pip/composer)
d.  git.py	Git operations	clone_repo(), _handle_branch_switch()
e.  docker.py	Docker setup	setup_docker(), container management


3. utils/ Files
File	Purpose	Key Functions
__init__.py	Exports utilities	__all__ = ['run_cmd']
common.py	Shared utilities	run_cmd() (safe command execution)


⚙️ Core Workflows
1. Cloning a Repository

    User selects "Existing Project" in main.py.

    git.clone_repo():

        Offers SSH/HTTPS cloning.

        Generates SSH keys if missing.

        Switches branches if requested.

2. Detecting Project Type

    project_type.detect_project_type() checks for:

        package.json (Node.js)

        composer.json (PHP)

        requirements.txt (Python)

        Docker files.

    Validates system tool versions (Node/PHP/Python).

3. Installing Dependencies

    Calls dependencies.install_dependencies():

        Node.js: Runs npm install.

        PHP: Runs composer install.

        Python: Runs pip install -r requirements.txt.

4. Docker Setup (Optional)

    If docker-compose.yml exists:

        docker.setup_docker() starts containers.

        Installs dependencies inside containers.

🚀 Usage Example
bash

python main.py

    Select option 2 (Existing Project).

    Enter Git repo URL.

    Tool auto-detects stack and installs dependencies.

🛠️ Extension Guide

To add support for Ruby:

    Create setup/ruby.py with:
    python

def detect_ruby():
    if Path("Gemfile").exists():
        print("✅ Ruby project detected")
        run_cmd("bundle install")

Update setup/__init__.py:
python

    from .ruby import detect_ruby
    __all__ = [..., 'detect_ruby']

📝 Notes

    Global Variables: Avoid them where possible (use return values).

    Error Handling: All commands use utils.common.run_cmd() for safety.
