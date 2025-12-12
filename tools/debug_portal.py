import sys
import os
import pygame
import math

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.managers.direction_manager import DirectionManager
from src.settings import display

# Mock Classes
class MockCamera:
    def get_offset(self):
        return pygame.math.Vector2(0, 0)

class MockPlayer:
    def __init__(self):
        self.pos = pygame.math.Vector2(display.WIDTH / 2, display.HEIGHT / 2)

class MockZom:
    def __init__(self, x, y):
        self.pos = pygame.math.Vector2(x, y)
        self.color = (255, 0, 0)

class MockGame:
    def __init__(self):
        self.player = MockPlayer()
        self.zombies = []
        self.camera = MockCamera()

def test_radial_logic():
    print("Initializing Mock Game for Radial Test...")
    pygame.init()
    
    # Ensure display constants
    display.WIDTH = 1280
    display.HEIGHT = 720
    
    game = MockGame()
    dm = DirectionManager(game)
    
    # Center: 640, 360
    # Radius: 350
    # Boundary Circle: X range [290, 990], Y range [10, 710]
    
    # Test 1: Enemy Off Screen (Right)
    # X = 2000. 
    print("\n--- Test 1: Enemy Off Screen (Right, 2000) ---")
    game.zombies = [MockZom(2000, 360)]
    dm.update()
    
    print(f"Is On Screen: {dm.is_on_screen}")
    print(f"Edge Point: {dm.edge_point}")
    print(f"Proximity: {dm.edge_proximity}")
    
    expected_x = 640 + 350 # 990
    expected_y = 360
    
    if dm.edge_point:
        print(f"Projected: {dm.edge_point}")
        if abs(dm.edge_point.x - expected_x) < 5:
            print("PASS: Projection correct.")
        else:
            print(f"FAIL: Expected ({expected_x}, {expected_y}), got {dm.edge_point}")
    else:
        print("FAIL: No edge point stored.")

    # Test 2: Angle Calculation
    if dm.edge_point:
        vec = dm.edge_point - dm.center
        angle = math.degrees(math.atan2(vec.y, vec.x))
        print(f"Angle: {angle} (Expected 0.0)")

    # Test 3: Rendering Simulation (Check Rect)
    if dm.edge_point:
        pos = dm.edge_point
        # Rotation Logic in UI
        direction = pos - dm.center
        angle = math.degrees(math.atan2(direction.y, direction.x))
        rotation = -angle - 90
        print(f"UI Rotation Calculation: {rotation} (Expected -90 for 0 angle)")

if __name__ == "__main__":
    test_radial_logic()
