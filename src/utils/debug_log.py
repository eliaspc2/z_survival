import pygame
from src.settings.debug import ALLOW_DEBUG

def log_debug(flag: bool, category: str, message: str):
    """
    Logs a debug message to the console with a consistent timestamp if:
    1. The global ALLOW_DEBUG is True.
    2. The specific feature flag (passed as argument) is True.
    
    Args:
        flag (bool): The specific debug flag for this category (e.g. DEBUG_SHAKE_EVENTS).
        category (str): Short label for the log category (e.g. "SHAKE", "COLLISION").
        message (str): The details to log.
    """
    if not ALLOW_DEBUG or not flag:
        return

    # Get timestamp in seconds, formatted to 3 decimal places
    ticks = pygame.time.get_ticks()
    time_str = f"{ticks / 1000.0:.3f}s"

    print(f"[{time_str}] {category}: {message}")
