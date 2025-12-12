import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

class FloatingText:
    """
    Represents a temporary text floating in the world (e.g. Damage numbers, Penalty).
    """
    def __init__(self, text, x, y, size=20, color=RED, speed=50, duration=1000):
        self.text = text
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, -speed) # Move up
        self.color = color
        self.duration = duration
        self.lifetime = duration
        self.font = pygame.font.Font(pygame.font.match_font(FONT_NAME), size)
        
    def update(self, dt):
        self.lifetime -= dt * 1000 # dt is seconds, lifetime is ms
        self.pos += self.vel * dt
        
    def is_alive(self):
        return self.lifetime > 0
        
    def draw(self, screen, offset):
        if self.lifetime <= 0: return
        
        # Fade Alpha
        alpha = 255
        if self.lifetime < 300: # Fade out last 300ms
            alpha = int(255 * (self.lifetime / 300))
            
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        
        rect = surf.get_rect(center=(self.pos.x + offset[0], self.pos.y + offset[1]))
        screen.blit(surf, rect)
