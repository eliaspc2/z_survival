
import pygame
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS, DEBUG_COLLISION_EVENTS
from src.utils.debug_log import log_debug
from src.localization import loc
from src.entities.player.bullet import PlayerBullet
# Imports for Restoration
from src.entities.zombies.standard.zombie import StandardZombie
from src.entities.zombies.fast.zombie import FastZombie
from src.entities.zombies.tank.zombie import TankZombie
from src.entities.zombies.ranged.zombie import RangedZombie
from src.entities.bosses.goliath.goliath import Goliath
from src.entities.bosses.hive.hive import Hive
from src.entities.bosses.hive.bee import Bee
from src.entities.powerups.medkit import Medkit
from src.entities.powerups.ammo import Ammo
from src.entities.powerups.shield import Shield
import random

class GameLogic:
    """
    Handles the core gameplay loop logic.
    
    Responsibility:
        - Entity updates.
        - Mechanic execution (Shooting, Skills).
        - Difficulty checks and application.
    """
    def __init__(self, game):
        self.game = game

    def update(self, dt):
        """
        Update the state of all game objects.
        """
        # Updates Player
        self.game.player.update(dt)
        
        # Input Actions
        if self.game.input.should_fire():
            # Shooting is frequent, maybe don't log every shot unless debugging inputs specifically?
            # User asked for confirmation of communication.
            # I'll log it but maybe control it via a flag if it's too much.
            # For now, I'll log it.
            # log_debug(DEBUG_INPUT, ...)
            # Let's check if we have a rate limit on logs? No.
            # I will only log if it's the start of a burst?
            # Or just log. The console is for debugging.
            # self.shoot() logs nothing currently.
            # I'll add a log inside shoot() or here.
            # But shoot() is also called by rapid fire.
            # Let's log here for "Input Received".
            pass # Too spammy?
            # Let's log "ENGINE: Fire requested" 
            # But 60 fps... 
            # I'll assume Fire is continuous.
            # Let's log only on state change? No, InputProvider checks every frame.
            # I'll skimp on Fire logging to avoid flooding, or use a throttle?
            # Or just for Dash/Pulse which are discrete.
            self.shoot()
            
        if self.game.input.should_dash():
            log_debug(ALLOW_DEBUG, "INPUT", "ENGINE: Executing DASH")
            self.game.player.dash()

        if self.game.input.should_pulse():
            log_debug(ALLOW_DEBUG, "INPUT", "ENGINE: Executing PULSE")
            self.game.player.pulse()
        
        # Update zombies separately (they need player_pos)
        player_pos = self.game.player.pos
        for zombie in self.game.zombies:
            zombie.update(player_pos, dt)
        
        # Update other sprites
        self.game.bullets.update(dt)
        self.game.spits.update(dt)
        self.game.powerups.update(dt)
        self.game.explosions.update(dt)
        
        # Rapid Fire Logic
        if self.game.player.rapid_fire_active:
            now = pygame.time.get_ticks()
            if now - self.game.player.last_auto_shot > self.game.player.rapid_fire_rate:
                self.shoot(auto=True)
                self.game.player.last_auto_shot = now # Fix: Update timer

        # Managers Update
        self.game.level_manager.update(dt)
        self.game.spawner.update()
        self.game.particles.update(dt)
        self.game.ui.update(dt)
        self.game.camera.update(dt)
        self.game.collisions.check_collisions()

    def shoot(self, auto=False):
        """
        Command the player to fire a projectile.
        """
        # Manual Cooldown Check
        if not auto:
            now = pygame.time.get_ticks()
            if now - self.game.player.last_shot < BULLET_RATE:
                return
            self.game.player.last_shot = now

        if self.game.input.get_aim_data_is_mouse():
            # Get Aim Pos from Input Provider (Already scaled or raw depending on provider)
            mx, my = self.game.input.get_aim_position()
            dx = mx - self.game.player.rect.centerx
            dy = my - self.game.player.rect.centery
            angle = math.atan2(dy, dx)
        else:
            angle = math.radians(self.game.player.rot)
            
        bullet = PlayerBullet(self.game, self.game.player.rect.centerx, self.game.player.rect.centery, angle, auto=auto)
        self.game.all_sprites.add(bullet)
        self.game.bullets.add(bullet)
        self.game.sounds.play('shoot')

    def apply_difficulty(self, diff):
        """
        Apply the selected difficulty settings to the game engine.
        """
        if diff in DIFFICULTY_SETTINGS:
            settings = DIFFICULTY_SETTINGS[diff]
            self.game.spawn_rate = settings["spawn_rate"]
            self.game.zombie_speed_mult = settings["zombie_speed_mult"]
            self.game.progressive = settings["progressive"]
            self.game.max_spits = settings.get("max_spits", 5) 
            self.game.spit_speed_mult = settings.get("spit_speed_mult", 1.0)
            self.game.hp_mult = settings.get("hp_mult", 1.0)
            self.game.dmg_mult = settings.get("dmg_mult", 1.0)
            self.game.powerup_lifetime = settings.get("powerup_lifetime", 10000)
            self.game.bullet_life_mult = settings.get("bullet_life_mult", 1.0)
            self.game.powerup_effect_mult = settings.get("powerup_effect_mult", 1.0)
            self.game.logger.add(loc("LOG_DIFFICULTY").format(settings['name']))
            
            self.game.last_difficulty = diff
            self.game.data_manager.data['preferences']['last_difficulty'] = diff
            self.game.data_manager.save()
            
        if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
                print(f"[DEBUG] [GameLogic] Difficulty Applied: {settings['name']} | SpawnRate: {self.game.spawn_rate} | SpeedMult: {self.game.zombie_speed_mult} | Progressive: {self.game.progressive}")

    # --- Session Persistence ---
    def capture_session(self):
        """
        Delegate state capture to Serializer.
        """
        from src.managers.data.game_serializer import GameSerializer
        return GameSerializer.capture_session(self.game)

    def restore_session(self, state):
        """
        Delegate restoration to Serializer.
        """
        from src.managers.data.game_serializer import GameSerializer
        GameSerializer.restore_session(self.game, state)
