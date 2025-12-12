import pygame
from src.entities.base.entity import GameEntity
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
from src.settings.debug import DEBUG_HIT_CIRCLE_COLOR

class Explosion(GameEntity):
    """
    Area of Effect explosion that damages the player.
    
    Behavior:
        - Spawns at a location and expands over time.
        - Damages the player once when the expanding radius reaches them.
        - Displays debug visualization when debug mode is active.
    """
    def __init__(self, game, x, y, radius=ZOMBIE_EXPLODE_RADIUS, damage=ZOMBIE_EXPLODE_DMG):
        super().__init__(game, x, y, groups=[game.all_sprites, game.explosions])
        self.width = radius * 2
        self.height = radius * 2
        self.radius = radius
        self.damage = damage
        self.lifetime = EXPLOSION_VISUAL_DURATION
        self.set_lifetime(self.lifetime)
        self.damage_applied = False
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.color = (EXPLOSION_COLOR_R, EXPLOSION_COLOR_G, EXPLOSION_COLOR_B, EXPLOSION_VISUAL_ALPHA)
        
        if self.game.debug.active:
            msg = f"Explosion Spawned @ ({int(x)}, {int(y)})"
            self.game.logger.add(msg)
            try:
                p_pos = f"({int(self.game.player.pos.x)}, {int(self.game.player.pos.y)})"
            except:
                p_pos = "N/A"
            print(f"[DEBUG] [Explosion] {msg} | PlayerPos: {p_pos}")
            
        # Visual Feedback: Strong Shake on Explosion Spawn
        self.game.camera.shake(SHAKE_INTENSITY_EXPLOSION, 400)

    def update(self, dt):
        super().update(dt)
        
        # Calculate expansion progress
        progress = 1 - (self.lifetime_timer.get_remaining() / self.lifetime)
        current_radius = int(self.radius * progress)
        
        # Visual rendering
        self.image.fill((0, 0, 0, 0))
        # Draw expanding circle
        pygame.draw.circle(self.image, (*self.color[:3], EXPLOSION_VISUAL_ALPHA), 
                          (self.radius, self.radius), current_radius)
        # Draw border
        pygame.draw.circle(self.image, (WHITE[0], WHITE[1], WHITE[2], EXPLOSION_BORDER_ALPHA), 
                          (self.radius, self.radius), current_radius, EXPLOSION_BORDER_WIDTH)
        
        # Damage detection (continuous expansion check)
        if not self.damage_applied:
            dist = pygame.math.Vector2(self.game.player.pos).distance_to(self.pos)
            if dist < current_radius + self.game.player.rect.width / 2:
                self.game.player.take_damage(self.damage)
                self.game.logger.add(loc("MSG_EXPLOSION_HIT"))
                self.damage_applied = True

        # Debug visualization (F1)
        if self.game.debug.active:
            # Draw hit radius indicator
            pygame.draw.circle(self.image, DEBUG_HIT_CIRCLE_COLOR, 
                              (self.radius, self.radius), current_radius, 1)
            
            # Log distance if player is nearby
            dist = pygame.math.Vector2(self.game.player.pos).distance_to(self.pos)
            if dist < EXPLOSION_DEBUG_RANGE:
                p_pos = f"({int(self.game.player.pos.x)}, {int(self.game.player.pos.y)})"
                print(f"[DEBUG] ExpRad: {current_radius} | P_Dist: {dist:.1f} | Hit: {self.damage_applied} | PlayerPos: {p_pos}")
