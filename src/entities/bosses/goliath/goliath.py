import pygame
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.boss import Boss

class Goliath(Boss):
    """
    Boss 1: A massive melee juggernaut.
    
    Abilities:
        - Charge: Rapidly dashes towards the player.
        - Earthquake: Slams ground dealing area damage.
    
    Behavior:
        - Follows player but pauses to execute large telegraphed attacks.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y, boss_type='goliath')
        
        # Stats overrides (Explicitly set using constants)
        self.max_health = BOSS_GOLIATH_HEALTH
        self.health = self.max_health
        self.speed = BOSS_GOLIATH_SPEED
        self.damage = BOSS_GOLIATH_DAMAGE
        self.score_value = BOSS_GOLIATH_SCORE
        self.color = BOSS_GOLIATH_COLOR
        self.scale = 2.5
        self.attack_range = BOSS_GOLIATH_ATTACK_RANGE
        self.glow_radius = BOSS_GOLIATH_GLOW_RADIUS
        
        # Load Image
        self.load_image(BOSS_GOLIATH_IMG)
        
        # Specific Logic Attributes
        self.is_charging = False
        self.is_warning = False
        self.charge_warning_start = 0
        self.charge_dir = pygame.math.Vector2(0,0)
        self.last_earthquake = 0
        self.earthquake_visual_time = 0
        
    def update(self, player_pos, dt):
        dist = self.pos.distance_to(player_pos)
        self.update_behavior(player_pos, dt, dist)
        super().update_movement(dt)
        super().update_rotation(player_pos)

    def update_behavior(self, player_pos, dt, dist):
        # Goliath Logic: Chase -> Charge -> Earthquake
        now = pygame.time.get_ticks()
        
        # Earthquake (Area Damage - Localized)
        if now - self.last_earthquake > BOSS_GOLIATH_QUAKE_CD: 
            if dist < BOSS_GOLIATH_QUAKE_RANGE:
                self.last_earthquake = now
                self.game.player.take_damage(BOSS_GOLIATH_QUAKE_DMG)
                self.game.player.trigger_visual_feedback(amount=BOSS_GOLIATH_QUAKE_DMG, color=RED, shake=20)
                self.game.logger.add("GOLIATH SMASH! (It hurts!)")
                self.earthquake_visual_time = now # Trigger Visual
        
        # Charge Logic with Warning
        if self.is_warning:
            # Warning State (Stop and telegraph)
            self.vel = pygame.math.Vector2(0, 0)
            if now - self.charge_warning_start > BOSS_GOLIATH_WARNING_DURATION: 
                self.is_warning = False
                self.is_charging = True
                self.last_special = now # Start charge timer
                
        elif self.is_charging:
            # Continue charging in straight line
            self.vel = self.charge_dir * BOSS_GOLIATH_CHARGE_SPEED 
            
            # Stop charge after some time or wall collision
            if now - self.last_special > BOSS_GOLIATH_CHARGE_DURATION: 
                self.is_charging = False
                self.vel = pygame.math.Vector2(0,0)
                self.special_cooldown = BOSS_GOLIATH_CHARGE_CD
                self.last_special = now
        else:
            # Normal movement
            direction = player_pos - self.pos
            if direction.magnitude() > 0:
                direction = direction.normalize()
            self.vel = direction * self.speed
            
            # Trigger Charge (Start Warning)
            if now - self.last_special > self.special_cooldown and dist < BOSS_GOLIATH_CHARGE_TRIGGER_DIST:
                self.is_warning = True
                self.charge_warning_start = now
                self.last_special = now # Reset timer
                self.charge_dir = direction
