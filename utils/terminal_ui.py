import sys
import time
import threading
from typing import Optional, Callable
from datetime import datetime

class TerminalUI:
    """Beautiful terminal UI with loading animations and proper formatting."""
    
    # Colors for terminal output
    COLORS = {
        'RESET': '\033[0m',
        'BOLD': '\033[1m',
        'DIM': '\033[2m',
        'UNDERLINE': '\033[4m',
        'BLINK': '\033[5m',
        'REVERSE': '\033[7m',
        'HIDDEN': '\033[8m',
        
        # Foreground colors
        'BLACK': '\033[30m',
        'RED': '\033[31m',
        'GREEN': '\033[32m',
        'YELLOW': '\033[33m',
        'BLUE': '\033[34m',
        'MAGENTA': '\033[35m',
        'CYAN': '\033[36m',
        'WHITE': '\033[37m',
        
        # Bright foreground colors
        'BRIGHT_BLACK': '\033[90m',
        'BRIGHT_RED': '\033[91m',
        'BRIGHT_GREEN': '\033[92m',
        'BRIGHT_YELLOW': '\033[93m',
        'BRIGHT_BLUE': '\033[94m',
        'BRIGHT_MAGENTA': '\033[95m',
        'BRIGHT_CYAN': '\033[96m',
        'BRIGHT_WHITE': '\033[97m',
        
        # Background colors
        'BG_BLACK': '\033[40m',
        'BG_RED': '\033[41m',
        'BG_GREEN': '\033[42m',
        'BG_YELLOW': '\033[43m',
        'BG_BLUE': '\033[44m',
        'BG_MAGENTA': '\033[45m',
        'BG_CYAN': '\033[46m',
        'BG_WHITE': '\033[47m',
        
        # Bright background colors
        'BG_BRIGHT_BLACK': '\033[100m',
        'BG_BRIGHT_RED': '\033[101m',
        'BG_BRIGHT_GREEN': '\033[102m',
        'BG_BRIGHT_YELLOW': '\033[103m',
        'BG_BRIGHT_BLUE': '\033[104m',
        'BG_BRIGHT_MAGENTA': '\033[105m',
        'BG_BRIGHT_CYAN': '\033[106m',
        'BG_BRIGHT_WHITE': '\033[107m',
    }
    
    def __init__(self):
        self.loading_thread = None
        self.loading_stop = False
        self.current_loading_message = ""
        self.matrix_mode = False
    
    def colorize(self, text: str, color: str) -> str:
        """Add color to text."""
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['RESET']}"
    
    def print_header(self, title: str):
        """Print a hi-tech header."""
        print("\n" + self.colorize("╔" + "═" * 58 + "╗", "BRIGHT_CYAN"))
        print(self.colorize("║", "BRIGHT_CYAN") + f" {self.colorize('⚡', 'BRIGHT_YELLOW')} {self.colorize(title, 'BOLD')} {self.colorize('⚡', 'BRIGHT_YELLOW')} " + self.colorize("║", "BRIGHT_CYAN"))
        print(self.colorize("╚" + "═" * 58 + "╝", "BRIGHT_CYAN"))
    
    def print_section(self, title: str):
        """Print a hi-tech section header."""
        print(f"\n{self.colorize('🔧', 'BRIGHT_MAGENTA')} {self.colorize(title, 'BOLD')}")
        print(self.colorize("─" * 50, "BRIGHT_MAGENTA"))
    
    def print_step(self, step_num: int, step_name: str):
        """Print a hi-tech step with number."""
        print(f"\n{self.colorize(f'▶ STEP {step_num}', 'BRIGHT_GREEN')}: {self.colorize(step_name, 'BOLD')}")
    
    def print_success(self, message: str):
        """Print a hi-tech success message."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('✓', 'BRIGHT_GREEN')} {message}")
    
    def print_error(self, message: str):
        """Print a hi-tech error message."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('✗', 'BRIGHT_RED')} {message}")
    
    def print_warning(self, message: str):
        """Print a hi-tech warning message."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('⚠', 'BRIGHT_YELLOW')} {message}")
    
    def print_info(self, message: str):
        """Print a hi-tech info message."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('ℹ', 'BRIGHT_CYAN')} {message}")
    
    def print_tool_status(self, tool: str, available: bool):
        """Print hi-tech tool availability status."""
        if available:
            print(f"  {self.colorize('✓', 'BRIGHT_GREEN')} {self.colorize(tool.upper(), 'BOLD')} {self.colorize('ONLINE', 'BRIGHT_GREEN')}")
        else:
            print(f"  {self.colorize('✗', 'BRIGHT_RED')} {self.colorize(tool.upper(), 'BOLD')} {self.colorize('OFFLINE', 'BRIGHT_RED')}")
    
    def start_loading(self, message: str = "Processing..."):
        """Start a loading animation with descriptive message."""
        self.current_loading_message = message
        self.loading_stop = False
        self.loading_thread = threading.Thread(target=self._loading_animation)
        self.loading_thread.daemon = True
        self.loading_thread.start()
    
    def stop_loading(self, completion_message: str = None):
        """Stop the loading animation with descriptive completion effect."""
        self.loading_stop = True
        if self.loading_thread:
            self.loading_thread.join(timeout=1)
        
        # Use provided completion message or default
        if completion_message is None:
            completion_message = "Operation completed successfully!"
        
        # Show completion with fully filled progress bar
        timestamp = datetime.now().strftime('%H:%M:%S')
        timestamp_colored = self.colorize(f"[{timestamp}]", "DIM")
        completion_spinner = self.colorize("✓", "BRIGHT_GREEN")
        completion_text = f"{self.colorize(completion_message, 'BRIGHT_GREEN')}"
        
        # Fully filled progress bar
        progress_bar = self.colorize("█" * 20, "BRIGHT_GREEN")
        
        # Print completion message
        print(f"\r{timestamp_colored} {completion_spinner} {completion_text} {progress_bar}", end="", flush=True)
        time.sleep(0.5)  # Show completion briefly
        print()  # New line
    
    def _loading_animation(self):
        """Hi-tech loading animation with descriptive message."""
        # Futuristic spinner frames
        frames = ["◢", "◣", "◤", "◥", "◢", "◣", "◤", "◥"]
        frame_idx = 0
        
        # Hi-tech progress bar characters
        progress_chars = ["░", "▒", "▓", "█"]
        char_idx = 0
        
        # Track progress for smooth animation
        progress = 0
        max_progress = 20
        
        while not self.loading_stop:
            # Gradually increase progress
            if progress < max_progress:
                progress += 0.5
            
            # Create hi-tech progress bar (20 segments)
            progress_segments = 20
            filled_segments = int(progress)
            progress_bar = ""
            
            for i in range(progress_segments):
                if i < filled_segments:
                    # Animated filled segments
                    progress_bar += self.colorize(progress_chars[char_idx % len(progress_chars)], "BRIGHT_RED")
                else:
                    progress_bar += self.colorize("░", "DIM")
            
            # Create the descriptive loading display
            loading_text = f"{self.colorize(self.current_loading_message, 'BRIGHT_WHITE')}"
            spinner = self.colorize(frames[frame_idx], "BRIGHT_CYAN")
            
            # Add hi-tech elements
            timestamp = datetime.now().strftime('%H:%M:%S')
            timestamp_colored = self.colorize(f"[{timestamp}]", "DIM")
            
            # Print the descriptive loading animation
            print(f"\r{timestamp_colored} {spinner} {loading_text} {progress_bar}", end="", flush=True)
            
            frame_idx = (frame_idx + 1) % len(frames)
            char_idx = (char_idx + 1) % len(progress_chars)
            time.sleep(0.08)
    
    def print_environment_check(self, tools: dict):
        """Print hi-tech environment validation results."""
        print(f"\n{self.colorize('🔍', 'BRIGHT_CYAN')} {self.colorize('SYSTEM VALIDATION', 'BOLD')}")
        print(self.colorize("═" * 50, "BRIGHT_CYAN"))
        
        for tool, available in tools.items():
            self.print_tool_status(tool, available)
        
        print(self.colorize("═" * 50, "BRIGHT_CYAN"))
    
    def print_operation_status(self, operation: str, status: str, details: str = ""):
        """Print hi-tech operation status."""
        status_emoji = {
            "started": "⚡",
            "success": "✓",
            "failed": "✗",
            "warning": "⚠",
            "info": "ℹ"
        }
        
        emoji = status_emoji.get(status, "•")
        status_color = {
            "started": "BRIGHT_BLUE",
            "success": "BRIGHT_GREEN",
            "failed": "BRIGHT_RED",
            "warning": "BRIGHT_YELLOW",
            "info": "BRIGHT_CYAN"
        }
        
        color = status_color.get(status, "WHITE")
        timestamp = datetime.now().strftime('%H:%M:%S')
        timestamp_colored = self.colorize(f"[{timestamp}]", "DIM")
        
        message = f"{timestamp_colored} {self.colorize(emoji, color)} {self.colorize(operation.upper(), 'BOLD')}: {self.colorize(status.upper(), color)}"
        
        if details:
            message += f" - {details}"
        
        print(message)
    
    def print_timestamp(self, message: str):
        """Print message with timestamp."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"{self.colorize(timestamp, 'DIM')} {message}")
    
    def print_separator(self):
        """Print a hi-tech separator line."""
        print(f"\n{self.colorize('═' * 60, 'BRIGHT_CYAN')}")
    
    def clear_screen(self):
        """Clear the terminal screen."""
        print("\033[2J\033[H", end="")
    
    def print_progress_bar(self, current: int, total: int, width: int = 50):
        """Print a hi-tech progress bar."""
        progress = int(width * current / total)
        filled_chars = ["░", "▒", "▓", "█"]
        bar = ""
        
        for i in range(width):
            if i < progress:
                bar += self.colorize(filled_chars[i % len(filled_chars)], "BRIGHT_GREEN")
            else:
                bar += self.colorize("░", "DIM")
        
        percentage = int(100 * current / total)
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"\r{self.colorize(f'[{timestamp}]', 'DIM')} [{bar}] {self.colorize(f'{percentage}%', 'BRIGHT_GREEN')}", end="", flush=True)
        if current == total:
            print()  # New line when complete

    def print_matrix_effect(self, text: str, duration: float = 2.0):
        """Print text with matrix-style effect."""
        import random
        import string
        
        chars = string.ascii_letters + string.digits + "!@#$%^&*()"
        original_text = text
        iterations = int(duration * 10)
        
        for i in range(iterations):
            # Create scrambled text
            scrambled = ""
            for char in original_text:
                if char == " ":
                    scrambled += " "
                else:
                    scrambled += random.choice(chars)
            
            # Gradually reveal the original text
            revealed = ""
            for j, char in enumerate(original_text):
                if j < (i / iterations) * len(original_text):
                    revealed += char
                else:
                    revealed += random.choice(chars)
            
            print(f"\r{self.colorize(revealed, 'BRIGHT_GREEN')}", end="", flush=True)
            time.sleep(0.1)
        
        print(f"\r{self.colorize(original_text, 'BRIGHT_GREEN')}")
    
    def print_scanning_effect(self, message: str):
        """Print a scanning effect message."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('SCANNING', 'BRIGHT_CYAN')} {message}")
        time.sleep(0.5)
        print(f"{self.colorize(f'[{timestamp}]', 'DIM')} {self.colorize('✓ SCAN COMPLETE', 'BRIGHT_GREEN')}")

# Global instance
terminal_ui = TerminalUI() 