import pygame
import math
from src.settings import display, gameplay
from src.core.game_controller import Game

class DirectionManager:
    """
    Handles mathematical calculations for directional indicators.
    Phase 1:
    - Tracks nearest enemy.
    - Calculates distance and angle.
    - Projects 3D-style vectors to 2D screen edges (clamping).
    """
    def __init__(self, game):
        self.game = game
        self.vector_to_target = pygame.math.Vector2(0, 0)
        self.angle = 0.0
        self.smoothed_angle = 0.0
        self.distance = 0.0 # Legacy but safe to keep
        
        # Threat Tracking
        self.primary_threat = None # Projectile or Enemy
        self.primary_threat_screen_pos = None
        self.primary_threat_type = "NONE" # "PROJECTILE", "ENEMY", "NONE"
        
        # Legacy/Internal
        self.closest_enemy = None 
        # (closest_enemy_screen_pos deprecated, use primary_threat_screen_pos)
        self.closest_enemy_screen_pos = None 

    def update(self):
        """Called every frame by Game loop."""
        if not self.game.player:
            self._reset_state()
            return
            
        # 1. Identify Threats
        closest_spit = self.get_nearest_spit()
        closest_enemy = self.get_nearest_enemy()
        
        # 2. Select Primary Threat (Priority: Projectile > Enemy)
        if closest_spit:
            self.primary_threat = closest_spit
            self.primary_threat_type = "PROJECTILE"
            # Spits might not have color, enforce one for UI
            if not hasattr(self.primary_threat, 'color'):
                self.primary_threat.color = (0, 255, 0) # Green for Acid
        elif closest_enemy:
            self.primary_threat = closest_enemy
            self.primary_threat_type = "ENEMY"
        else:
            self._reset_state()
            return

        # 3. Update Math for Primary Threat
        self.closest_enemy = closest_enemy # Keep track for other logic if needed
        self._update_math()

    def _reset_state(self):
        self.primary_threat = None
        self.primary_threat_screen_pos = None
        self.primary_threat_type = "NONE"
        self.closest_enemy = None
        self.closest_enemy_screen_pos = None

    def get_nearest_spit(self):
        """Scans active hostile projectiles (Spits)."""
        if not hasattr(self.game, 'spits') or not self.game.spits:
            return None
            
        player_pos = self.game.player.pos
        min_dist_sq = float('inf')
        nearest = None
        
        for spit in self.game.spits:
            d_sq = player_pos.distance_squared_to(spit.pos)
            if d_sq < min_dist_sq:
                min_dist_sq = d_sq
                nearest = spit
                
        return nearest

    def get_nearest_enemy(self):
        """Scans all active zombies."""
        if not self.game.zombies:
            return None
        
        player_pos = self.game.player.pos
        min_dist_sq = float('inf')
        nearest = None

        for zombie in self.game.zombies:
            d_sq = player_pos.distance_squared_to(zombie.pos)
            if d_sq < min_dist_sq:
                min_dist_sq = d_sq
                nearest = zombie
        
        return nearest

    def _update_math(self):
        """Calculates vectors and angles for the PRIMARY THREAT."""
        if not self.primary_threat:
            return

        player_pos = self.game.player.pos
        target_pos = self.primary_threat.pos
        
        # Vector from Player to Threat
        self.vector_to_target = target_pos - player_pos
        
        # Angle
        self.angle = math.degrees(math.atan2(self.vector_to_target.y, self.vector_to_target.x))
        
        # Smooth Angle
        diff = (self.angle - self.smoothed_angle + 180) % 360 - 180
        self.smoothed_angle += diff * 0.2
        self.smoothed_angle %= 360
        
        # Screen Position (for UI)
        if hasattr(self.game, 'camera'):
            offset = self.game.camera.get_offset()
            screen_pos = target_pos + offset
            
            # Update public properties
            self.primary_threat_screen_pos = screen_pos
            self.closest_enemy_screen_pos = screen_pos # Backwards compatibility/Alias
            
            # NOTE: Projection Logic has been moved to UIManager (Task O)
            # DirectionManager is now only responsible for identifying the target Data.


if __name__ == "__main__":
    import sys
    import os
    # Add project root to path
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

    # Internal Unit Test
    print("Running DirectionManager Math Test...")
    pygame.init()
    
    # Mock Game/Player/Enemy
    class MockEntity:
        def __init__(self, x, y): self.pos = pygame.math.Vector2(x, y)
    
    class MockGame:
        def __init__(self):
            self.player = MockEntity(640, 360) # Center
            self.zombies = []
    
    game = MockGame()
    dm = DirectionManager(game)
    
    # Test 1: Nearest Enemy
    e1 = MockEntity(740, 360) # 100px right
    e2 = MockEntity(640, 460) # 100px down
    game.zombies = [e1, e2]
    
    # Force nearest check
    dm.update() # e1 is first, distance tied. 
    # Actually distance is same. Let's move e2 further.
    e2.pos = pygame.math.Vector2(640, 560)
    dm.update()
    
    print(f"Nearest Enemy Distance: {dm.distance} (Expected 100.0)")
    print(f"Angle: {dm.angle} (Expected 0.0)")
    
    # Test 2: Projection
    # Target is way off screen (2000, 360) (Right)
    target_screen = pygame.math.Vector2(2000, 360) 
    proj = dm.get_screen_edge_projection(target_screen)
    print(f"Projection (Right): {proj} (Expected ~1280, 360)")
    
    # Target is Top-Left (-2000, -2000)
    target_screen = pygame.math.Vector2(-2000, -2000)
    proj = dm.get_screen_edge_projection(target_screen)
    print(f"Projection (Top-Left): {proj} (Expected 0, 0 or close based on aspect ratio)")

    print("Test Complete.")
