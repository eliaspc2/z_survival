import pygame
import random
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.entity import GameEntity
from src.entities.base.particle import Particle
from src.entities.base.vfx import GhostSprite, PulseWave


class ParticleManager:
    """
    Manages visual particle effects.

    Responsibility:
        - Creates and updates temporary particle sprites (Blood, Explosions).
        - Handles lifecycle of particles (fading, shrinking).
    """
    def __init__(self, game):
        self.game = game
        self.particles = pygame.sprite.Group()

    def create_dash_trail(self, player):
        """
        Creates a ghost trail behind the player.
        """
        # Create multiple ghosts for a "speed" effect
        for i in range(3):
            alpha = 100 - (i * 20)
            offset_factor = i * 5
            # We might need to handle offset if player moved?
            # For now, just spawn them slightly offset or just one is fine if frequent.
            # Let's just spawn one strong one, but maybe colorized?
            p = GhostSprite(self.game, player.rect.centerx, player.rect.centery, 
                           player.image, duration=300, start_alpha=150)
            p.image.fill((0, 255, 255, 50), special_flags=pygame.BLEND_RGBA_ADD) # Cyan tint
            self.game.all_sprites.add(p)
            self.particles.add(p) # CRITICAL: Add to update group!

    def create_pulse_wave(self, x, y):
        """
        Creates an expanding energy ring.
        """
        # Main Ring
        p = PulseWave(self.game, x, y)
        self.game.all_sprites.add(p)
        self.particles.add(p) # CRITICAL: Add to update group!
        
        # Secondary Ring (Faster/Smaller)
        # We need to support color/speed in PulseWave init?
        # Assuming PulseWave is simple for now. 
        # Let's spawn some particles outward!
        for i in range(12):
            angle = (i / 12) * 360
            speed = 300
            vx = speed * math.cos(math.radians(angle))
            vy = speed * math.sin(math.radians(angle))
            # Create particle with velocity? 
            # Particle class supports speed but direction is random in update?
            # It uses `vel = vec(random, random)`. 
            # I should use a DirectionalParticle if available or hack it.
            # Standard Particle is random direction.
            pass

    def create_blood_splatter(self, x, y, color=GREEN):
        """
        Instantiate a burst of particles to simulate blood/goo.
        
        Args:
            x (int): X coordinate.
            y (int): Y coordinate.
            color (tuple): RGB color of the blood.
        """
        # Create a burst of particles
        for _ in range(random.randint(BLOOD_SPLATTER_COUNT_MIN, BLOOD_SPLATTER_COUNT_MAX)):
            speed = random.uniform(BLOOD_SPEED_MIN, BLOOD_SPEED_MAX)
            lifetime = random.randint(BLOOD_LIFETIME_MIN, BLOOD_LIFETIME_MAX)
            p = Particle(self.game, x, y, color, speed, lifetime)
            self.particles.add(p)
            self.game.all_sprites.add(p)

    def create_fizzle(self, x, y):
        """
        Small grey puff for missed shots.
        """
        for _ in range(3):
            speed = random.uniform(20, 50)
            lifetime = random.randint(200, 400)
            p = Particle(self.game, x, y, LIGHTGREY, speed, lifetime)
            self.particles.add(p)
            self.game.all_sprites.add(p)

    def update(self, dt):
        """
        Update state of all active particles.
        """
        self.particles.update(dt)

    def draw(self, screen):
        """
        Render particles. 
        Note: Currently unused as particles are added to all_sprites group 
        and drawn by the main Game loop.
        """
        # Particles are sprites, so they are drawn by all_sprites group usually.
        # But if we want them separate or above/below, we can draw them here.
        # Currently Main.py draws all_sprites.
        pass
