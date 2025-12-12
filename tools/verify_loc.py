
import sys
import os

# Setup path
sys.path.append(os.getcwd())

from src.settings.general import LANGUAGE
print(f"Current Config Language: {LANGUAGE}")

from src.localization import loc, get_current_language
print(f"Loaded Language: {get_current_language()}")

print("-" * 20)
print(f"TITLE: {loc('TITLE')}")
print(f"GAME_OVER_TEXT: {loc('GAME_OVER_TEXT')}")
print(f"DIFF_EASY: {loc('DIFF_EASY')}")

# Verify Fallback
print(f"MISSING_KEY: {loc('NON_EXISTENT_KEY')}")
