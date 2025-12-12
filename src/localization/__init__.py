"""
Localization Provider.
Loads the correct language module based on configuration.
"""
import sys
from src.settings.general import LANGUAGE

# Import language modules
from . import pt_pt
from . import en_gb

# Map language codes to modules
_LANG_MODULES = {
    "pt_pt": pt_pt,
    "en_gb": en_gb
}

# Load active module
_current_module = _LANG_MODULES.get(LANGUAGE, pt_pt)

def loc(key):
    """
    Retrieve a localized string by key.
    
    Args:
        key (str): The constant name (e.g. 'TITLE', 'LOG_KILL').
        
    Returns:
        The localized string or 'MISSING:KEY' if not found.
    """
    return getattr(_current_module, key, f"MISSING:{key}")

def get_current_language():
    return LANGUAGE
