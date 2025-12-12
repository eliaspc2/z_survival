import os
import sys

def get_root_dir() -> str:
    """
    Returns the absolute path to the project root directory.
    Reliable for both script execution and frozen (exe) mode.
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller OneFile: Assets are in temp folder
            return sys._MEIPASS
        else:
            # PyInstaller OneDir: Assets are next to executable
            return os.path.dirname(sys.executable)
    else:
        # Running as script. This file is in src/utils/paths.py
        # So root is up 3 levels: src/utils/ -> src/ -> root
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.abspath(os.path.join(current_dir, "..", ".."))

def get_asset_path(*paths: str) -> str:
    """
    Constructs an absolute path to an asset file.
    Usage: get_asset_path("img", "player.png")
    """
    return os.path.join(get_root_dir(), *paths)

def resolve_path(path: str) -> str:
    """
    Resolves a path that might be relative to the root.
    """
    if os.path.isabs(path):
        return path
    return os.path.join(get_root_dir(), path)
