
import os

ROOT = os.path.dirname(os.path.dirname(__file__)) # tools/.. -> root
SRC = os.path.join(ROOT, "src")

def run():
    print("Checking file sizes...")
    for root, dirs, files in os.walk(SRC):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        lines = len(f.readlines())
                    if lines > 250:
                        print(f"[LARGE] {path}: {lines} lines")
                    elif lines > 150:
                        print(f"[MEDIUM] {path}: {lines} lines")
                except Exception as e:
                    print(f"Error reading {path}: {e}")

if __name__ == "__main__":
    run()
