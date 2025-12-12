"""
Maintenance Runner - Post-Maintenance Verification System.

Provides routines to verify project consistency after maintenance tasks.
Ensures ALLOW_DEBUG is temporarily enabled for testing, then restored.
"""

import sys
import os
from datetime import datetime

# Add project root to path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def run_post_maintenance_check() -> bool:
    """
    Execute post-maintenance verification routine.
    
    Steps:
        1. Save current ALLOW_DEBUG state.
        2. Temporarily enable ALLOW_DEBUG.
        3. Run sanity checks (imports, basic init).
        4. Restore original ALLOW_DEBUG state.
        5. Log result to dev_changelog.md.
    
    Returns:
        True if all checks passed, False otherwise.
    """
    from src.settings import debug as debug_settings
    
    original_debug_state = debug_settings.ALLOW_DEBUG
    checks_passed = True
    error_message = None
    
    try:
        # Step 1: Enable debug temporarily
        debug_settings.ALLOW_DEBUG = True
        
        # Step 2: Run sanity checks
        checks_passed = _run_sanity_checks()
        
    except Exception as e:
        checks_passed = False
        error_message = str(e)
        
    finally:
        # Step 3: ALWAYS restore original state
        debug_settings.ALLOW_DEBUG = original_debug_state
    
    # Step 4: Log result
    _log_verification_result(checks_passed, error_message)
    
    return checks_passed


def can_run_backup() -> bool:
    """
    Check if backup is allowed to run.
    
    Returns:
        True if ALLOW_DEBUG is False (production-safe), False otherwise.
    """
    from src.settings import debug as debug_settings
    
    if debug_settings.ALLOW_DEBUG:
        _log_backup_blocked()
        return False
    return True


def _run_sanity_checks() -> bool:
    """
    Execute minimal sanity checks.
    
    Checks:
        - Core module imports succeed.
        - Settings modules load without error.
        - Asset paths are valid.
    
    Returns:
        True if all checks pass.
    """
    try:
        # Check 1: Core imports
        from src.core import game_controller
        from src.managers import spawn_manager, collision_manager
        from src.entities.player import player
        
        # Check 2: Settings load
        from src.settings import display, gameplay, enemies, ui
        
        # Check 3: Asset manager exists
        from src.managers import asset_manager
        
        # Check 4: Update File Manifest (New Governance Rule)
        import subprocess
        manifest_script = os.path.join(PROJECT_ROOT, "tools", "update_manifest.py")
        subprocess.run([sys.executable, manifest_script], check=True, capture_output=True)
        
        return True
        
    except ImportError as e:
        print(f"[MAINT_CHECK] Import Error: {e}")
        return False
    except Exception as e:
        print(f"[MAINT_CHECK] Unexpected Error: {e}")
        return False


def _log_verification_result(passed: bool, error: str = None):
    """Append verification result to dev_changelog.md."""
    changelog_path = os.path.join(PROJECT_ROOT, "docs", "dev_changelog.md")
    today = datetime.now().strftime("%Y-%m-%d")
    
    if passed:
        entry = f"{today} — MAINT — Post-maintenance verification PASSED\n"
    else:
        entry = f"{today} — MAINT — Post-maintenance verification FAILED: {error or 'Unknown error'}\n"
    
    try:
        with open(changelog_path, "a", encoding="utf-8") as f:
            f.write(entry)
    except IOError as e:
        print(f"[MAINT_CHECK] Could not write to dev_changelog.md: {e}")


def _log_backup_blocked():
    """Log that backup was blocked due to ALLOW_DEBUG being True."""
    changelog_path = os.path.join(PROJECT_ROOT, "docs", "dev_changelog.md")
    today = datetime.now().strftime("%Y-%m-%d")
    entry = f"{today} — MAINT — Backup BLOCKED: ALLOW_DEBUG is True\n"
    
    try:
        with open(changelog_path, "a", encoding="utf-8") as f:
            f.write(entry)
    except IOError as e:
        print(f"[MAINT_CHECK] Could not write to dev_changelog.md: {e}")


if __name__ == "__main__":
    # Allow running directly for testing
    print("Running Post-Maintenance Verification...")
    result = run_post_maintenance_check()
    print(f"Result: {'PASSED' if result else 'FAILED'}")
