# Expose key functions at package level
from .project_detection import project_detection
from .dependencies import install_dependencies
from .git import clone_repo

__all__ = [
    'project_detection',
    'install_dependencies', 
    'clone_repo',
]
