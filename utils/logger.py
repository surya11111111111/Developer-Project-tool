import logging
import logging.handlers
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels."""
    
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def format(self, record):
        # Add color to the level name
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
        
        # Add timestamp
        record.timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return super().format(record)

class ProjectLogger:
    """Comprehensive logging system for the project setup tool."""
    
    def __init__(self, name: str = "auto-setup", log_level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup file handlers only (no console output)."""
        
        # Create logs directory if it doesn't exist
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / "auto-setup.log",
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Error file handler for critical errors
        error_handler = logging.handlers.RotatingFileHandler(
            log_dir / "errors.log",
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_formatter)
        self.logger.addHandler(error_handler)
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str, exc_info: Optional[Exception] = None):
        """Log error message with optional exception info."""
        if exc_info:
            self.logger.error(f"{message}", exc_info=True)
        else:
            self.logger.error(message)
    
    def critical(self, message: str, exc_info: Optional[Exception] = None):
        """Log critical error message."""
        if exc_info:
            self.logger.critical(f"{message}", exc_info=True)
        else:
            self.logger.critical(message)
    
    def log_operation(self, operation: str, status: str, details: str = ""):
        """Log operation with status and details."""
        status_emoji = {
            "started": "🚀",
            "success": "✅",
            "failed": "❌",
            "warning": "⚠️",
            "info": "ℹ️"
        }
        
        emoji = status_emoji.get(status, "📝")
        message = f"{emoji} {operation}: {status}"
        if details:
            message += f" - {details}"
        
        if status == "failed":
            self.error(message)
        elif status == "warning":
            self.warning(message)
        else:
            self.info(message)

# Global logger instance
logger = ProjectLogger() 