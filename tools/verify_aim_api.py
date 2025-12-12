import sys
import os
import pygame
import math

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Mock Classes
class MockCamera:
    def get_offset(self):
        return pygame.math.Vector2(-100, -100) # Offset (-100, -100) means Camera is at (100, 100)

class MockEntity:
    def __init__(self, x, y, rot=0):
        self.pos = pygame.math.Vector2(x, y)
        self.rot = rot

class MockInput:
    def __init__(self):
        self.is_mouse = True
        self.mouse_pos = (200, 200) # Screen Coords

    def get_aim_data_is_mouse(self):
        return self.is_mouse
    
    def get_aim_position(self):
        return self.mouse_pos

# Mock Game
class MockGame:
    def __init__(self):
        self.camera = MockCamera()
        self.player = MockEntity(100, 100, 0) # World (100, 100). Offset (-100, -100). Screen (0,0).
        self.input = MockInput()

    # Import the function we wrote (by copy-paste or import if possible, but import is hard due to class method)
    # We will replicate the method code EXACTLY as written in the verification script
    def get_aim_line_end(self):
        # 1. Get Player Screen Position
        offset = self.camera.get_offset()
        player_screen = self.player.pos + offset
        
        # 2. Determine Angle
        angle = 0.0
        
        if self.input.get_aim_data_is_mouse():
            mx, my = self.input.get_aim_position()
            target_screen = pygame.math.Vector2(mx, my)
            direction = target_screen - player_screen
            angle = math.atan2(direction.y, direction.x)
        else:
            angle = math.radians(self.player.rot)
            
        # 3. Calculate Tip Position
        # From UI settings
        AIM_U_OFFSET = 30 # standard, usually defined in UI
        AIM_LINE_LENGTH = 100
        distance = AIM_U_OFFSET + AIM_LINE_LENGTH
        
        tip_x = player_screen.x + math.cos(angle) * distance
        tip_y = player_screen.y + math.sin(angle) * distance
        
        return pygame.math.Vector2(tip_x, tip_y)

if __name__ == "__main__":
    game = MockGame()
    
    # Test 1: Mouse at (100, 0). Player at (0,0) Screen.
    # Direction: Right (Angle 0)
    game.input.mouse_pos = (100, 0)
    result = game.get_aim_line_end()
    print(f"Test 1 (Mouse Right): {result}")
    # Expected: (0,0) + (130, 0) = (130, 0) if dist is 130.
    
    # Test 2: Keyboard. Rot 90 (Down).
    game.input.is_mouse = False
    game.player.rot = 90
    result = game.get_aim_line_end()
    print(f"Test 2 (Key Down): {result}")
    # Expected: (0,0) + (0, 130) = (0, 130).

