"""
Pre-Compile Configuration Manager.

Manages Release Configuration:
1. --setup: Backs up debug.py and enforces Release settings (Debug=False, Audio=True, Cheats=False).
2. --restore: Restores debug.py from the backup.

Usage:
    python tools/pre_compile_check.py --setup
    python tools/pre_compile_check.py --restore
"""

import sys
import os
import re
import shutil
import argparse

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "src", "settings", "debug.py")
BACKUP_PATH = SETTINGS_PATH + ".bak"

def enforce_setting(content, key, value):
    """Regex replace a setting definition."""
    # Pattern looks for KEY = Value with optional whitespace and comments
    pattern = r"^" + re.escape(key) + r"\s*=\s*.*"
    replacement = f"{key} = {value}"
    
    if re.search(pattern, content, re.MULTILINE):
        return re.sub(pattern, replacement, content, flags=re.MULTILINE)
    else:
        # If not found, append it (safety fallback, though file should have it)
        return content + f"\n{replacement}\n"

def run_setup():
    """Backup config and enforce Release settings."""
    print("[CONFIG] Running Setup for Release...")
    
    if os.path.exists(BACKUP_PATH):
        print(f"[WARN] Backup file already exists: {BACKUP_PATH}")
        print("       Skipping backup to avoid overwriting original state.")
        print("       Using existing backup as reference.")
    else:
        try:
            shutil.copy2(SETTINGS_PATH, BACKUP_PATH)
            print(f"[CONFIG] Created backup: {BACKUP_PATH}")
        except Exception as e:
            print(f"[ERROR] Failed to create backup: {e}")
            return False

    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            content = f.read()
            
        new_content = content
        
        # Enforce Rules
        # 1. ALLOW_DEBUG = False
        new_content = enforce_setting(new_content, "ALLOW_DEBUG", "False")
        # 2. GOD_MODE = False
        new_content = enforce_setting(new_content, "GOD_MODE", "False")
        # 3. ENABLE_AUDIO = True
        new_content = enforce_setting(new_content, "ENABLE_AUDIO", "True")
        # 4. INVERT_MOUSE_BUTTONS = False
        new_content = enforce_setting(new_content, "INVERT_MOUSE_BUTTONS", "False")
        # 5. SHOW_ZOMBIE_COUNTDOWN = False
        new_content = enforce_setting(new_content, "SHOW_ZOMBIE_COUNTDOWN", "False")

        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            f.write(new_content)
            
        print("[CONFIG] Enforced Release settings.")
        return True

    except Exception as e:
        print(f"[ERROR] Failed to modify settings: {e}")
        # Try to restore if we messed up half-way
        if os.path.exists(BACKUP_PATH):
             shutil.copy2(BACKUP_PATH, SETTINGS_PATH)
        return False

def run_restore():
    """Restore original config from backup."""
    print("[CONFIG] Restoring original settings...")
    
    if not os.path.exists(BACKUP_PATH):
        print("[WARN] No backup file found. Cannot restore.")
        return True # Not explicit failure, just nothing to do
        
    try:
        shutil.copy2(BACKUP_PATH, SETTINGS_PATH)
        os.remove(BACKUP_PATH)
        print("[CONFIG] Settings restored successfully.")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to restore settings: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manage Release Configuration")
    parser.add_argument("--setup", action="store_true", help="Enforce release settings")
    parser.add_argument("--restore", action="store_true", help="Restore original settings")
    
    args = parser.parse_args()
    
    if args.setup:
        if not run_setup():
            sys.exit(1)
    elif args.restore:
        if not run_restore():
            sys.exit(1)
    else:
        # Default behavior (legacy fallback or error)
        print("Please specify --setup or --restore")
        sys.exit(1)
