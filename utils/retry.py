import time
import random
from functools import wraps
from typing import Callable, Any, Optional, Type, Tuple, Union
from utils.logger import logger

class RetryConfig:
    """Configuration for retry behavior."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
        retry_on_exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
        self.retry_on_exceptions = retry_on_exceptions

class RetryHandler:
    """Handles retry logic with exponential backoff and jitter."""
    
    def __init__(self, config: RetryConfig):
        self.config = config
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay with exponential backoff and optional jitter."""
        delay = min(
            self.config.base_delay * (self.config.exponential_base ** (attempt - 1)),
            self.config.max_delay
        )
        
        if self.config.jitter:
            # Add random jitter to prevent thundering herd
            jitter = random.uniform(0, 0.1 * delay)
            delay += jitter
        
        return delay
    
    def should_retry(self, exception: Exception) -> bool:
        """Determine if the exception should trigger a retry."""
        return isinstance(exception, self.config.retry_on_exceptions)

def retry_operation(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retry_on_exceptions: Tuple[Type[Exception], ...] = (Exception,),
    operation_name: str = "Operation"
):
    """
    Decorator for retry operations with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
        exponential_base: Base for exponential backoff
        jitter: Whether to add random jitter
        retry_on_exceptions: Tuple of exceptions to retry on
        operation_name: Name of the operation for logging
    """
    
    config = RetryConfig(
        max_attempts=max_attempts,
        base_delay=base_delay,
        max_delay=max_delay,
        exponential_base=exponential_base,
        jitter=jitter,
        retry_on_exceptions=retry_on_exceptions
    )
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            handler = RetryHandler(config)
            last_exception = None
            
            for attempt in range(1, config.max_attempts + 1):
                try:
                    logger.info(f"Attempting {operation_name} (attempt {attempt}/{config.max_attempts})")
                    result = func(*args, **kwargs)
                    logger.log_operation(operation_name, "success", f"Completed on attempt {attempt}")
                    return result
                    
                except Exception as e:
                    last_exception = e
                    
                    if not handler.should_retry(e):
                        logger.error(f"Non-retryable exception in {operation_name}: {str(e)}")
                        raise
                    
                    if attempt < config.max_attempts:
                        delay = handler.calculate_delay(attempt)
                        logger.warning(
                            f"{operation_name} failed (attempt {attempt}/{config.max_attempts}): {str(e)}. "
                            f"Retrying in {delay:.2f} seconds..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(f"{operation_name} failed after {config.max_attempts} attempts: {str(e)}")
                        raise last_exception
            
            return None  # Should never reach here
        
        return wrapper
    
    return decorator

class NetworkRetryMixin:
    """Mixin class for network operations with retry capabilities."""
    
    def __init__(self):
        self.network_config = RetryConfig(
            max_attempts=5,
            base_delay=2.0,
            max_delay=30.0,
            exponential_base=2.0,
            jitter=True,
            retry_on_exceptions=(ConnectionError, TimeoutError, OSError)
        )
    
    @retry_operation(
        max_attempts=5,
        base_delay=2.0,
        max_delay=30.0,
        operation_name="Network Operation"
    )
    def execute_with_retry(self, operation: Callable, *args, **kwargs) -> Any:
        """Execute an operation with retry logic."""
        return operation(*args, **kwargs)
    
    def git_operation_with_retry(self, git_command: str, operation_name: str = "Git Operation") -> Optional[str]:
        """Execute git command with retry logic."""
        from utils.common import run_cmd
        
        @retry_operation(
            max_attempts=3,
            base_delay=1.0,
            max_delay=10.0,
            operation_name=operation_name
        )
        def execute_git_command():
            result = run_cmd(git_command)
            if result is None:
                raise RuntimeError(f"Git command failed: {git_command}")
            return result
        
        try:
            return execute_git_command()
        except Exception as e:
            logger.error(f"Git operation failed after retries: {str(e)}")
            return None

# Predefined retry configurations for common operations
GIT_RETRY_CONFIG = RetryConfig(
    max_attempts=3,
    base_delay=1.0,
    max_delay=10.0,
    exponential_base=2.0,
    jitter=True,
    retry_on_exceptions=(RuntimeError, OSError)
)

NETWORK_RETRY_CONFIG = RetryConfig(
    max_attempts=5,
    base_delay=2.0,
    max_delay=30.0,
    exponential_base=2.0,
    jitter=True,
    retry_on_exceptions=(ConnectionError, TimeoutError, OSError)
)

INSTALL_RETRY_CONFIG = RetryConfig(
    max_attempts=2,
    base_delay=5.0,
    max_delay=20.0,
    exponential_base=2.0,
    jitter=False,
    retry_on_exceptions=(RuntimeError, OSError)
) 