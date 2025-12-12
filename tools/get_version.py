import sys
import os

# Add project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.settings.display import VERSION

if __name__ == "__main__":
    # Ensure clean output
    print(VERSION)
