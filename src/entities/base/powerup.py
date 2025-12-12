import pygame
import os
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.entity import GameEntity

class PowerUp(GameEntity):
    """
    Base class for collectible items.
    
    Purpose:
        Represents an item on the ground that the player can collect to gain
        beneficial effects (Health, Ammo, Buffs).
        
    Responsibility:
        - Rendering: Displays the correct icon.
        - Animation: Implements a 'bobbing' motion (sine wave).
        - Lifetime: Despawns after a configurable duration.
        - Interface: Defines abstract `apply_effect` for subclasses.

    Behavior:
        - Spawns at a fixed location but floats up and down.
        - Removes itself from the game if not picked up in time.

    Dependencies:
        - GameEntity: Handles basic group management.
        - Game: Reads global settings (like lifetime).

    Maintenance Notes:
        - Subclasses (Medkit, Ammo) MUST override `apply_effect(player)`.
    """
    def __init__(self, game, x, y, p_type):
        super().__init__(game, x, y, groups=[game.all_sprites, game.powerups])
        self.p_type = p_type
        self.spawn_time = pygame.time.get_ticks()
        
        # Load Image
        # Filename convention: "powerup_{type}.png"
        img_file = f"items/powerup_{p_type}.png"
        # AssetManager handles loading and placeholder on error
        self.image = self.game.assets.get_image(img_file)
        self.image = pygame.transform.scale(self.image, (POWERUP_SIZE, POWERUP_SIZE))
            
        self.rect = self.image.get_rect()
        self.rect.center = self.pos
        self.hitbox = self.rect # Hitbox same as rect
        
        # Bobbing Animation
        self.start_y = y
        self.bob_speed = 5
        self.bob_amp = 5

    def update(self, dt):
        # Despawn
        lifetime = getattr(self.game, 'powerup_lifetime', POWERUP_LIFETIME)
        if pygame.time.get_ticks() - self.spawn_time > lifetime:
            from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS
            from src.utils.debug_log import log_debug
            if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
                log_debug(DEBUG_GAME_EVENTS, "POWERUP", f"expire '{self.p_type}'")
            self.kill()
            
        # Bobbing
        offset = math.sin(pygame.time.get_ticks() / 200) * self.bob_amp
        self.rect.centery = self.start_y + offset

    def apply_effect(self, player):
        """Override in subclasses."""
        pass
