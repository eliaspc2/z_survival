import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
from src.entities.base.boss import Boss
from src.utils.timer import Timer

class LevelManager:
    """
    Manages game progression, difficulty scaling, and boss triggers.
    
    Responsibility:
        - Tracks time to Level Up.
        - Increases Game Level.
        - Adjusts Global Difficulty (Spawn Rate, Speed).
        - Triggers Boss Spawns.
        - Checks Violation Conditions (Victory).
    """
    def __init__(self, game):
        self.game = game
        self.timer = Timer(LEVEL_UP_TIME, autostart=True) 
        # Note: self.game.last_level_up was used in game.py init. 
        # We should migrate that state here or reference it from game.
        # Ideally, LevelManager holds the state.
        
    def update(self, dt):
        """
        Monitor progression and handle Infinite Difficulty.
        """
        # Infinite Difficulty Scaling (Progressive Mode)
        if self.game.progressive:
            # User Formula: Continuous increase over time
            # 0.015 per second means +0.9 difficulty per minute.
            self.game.current_difficulty += dt * 0.015
            
            diff = self.game.current_difficulty
            
            # Apply Scaling based on Difficulty Factor
            # Base values assumed from Diff 4 (Prog) settings
            base_spawn = 2500 
            self.game.spawn_rate = max(SPAWN_MIN_RATE, base_spawn / diff)
            
            # Stats Scaling
            self.game.zombie_speed_mult = 0.6 * (1 + diff * 0.1)
            self.game.dmg_mult = 1.0 * (1 + diff * 0.15)
            self.game.hp_mult = 1.0 * (1 + diff * 0.2)
            
            # Debug Log periodically? No, too spammy.

        # BOSS CHECK
        boss_alive = any(isinstance(s, Boss) for s in self.game.zombies)
        
        # Immediate Victory Condition: Level 10 completed (Boss dead) - CLASSIC MODE
        if not self.game.progressive and self.game.level == BOSS_LEVEL_HIVE and not boss_alive:
            self.trigger_victory()
            return

        if boss_alive:
            # Keep resetting timer so we don't double level immediately after
            self.timer.start()
            return

        if self.timer.is_finished():
            self.level_up(pygame.time.get_ticks())

        # AutoPlay Boss Trigger


    def trigger_victory(self):
        """Trigger the victory state."""
        if not self.game.victory: # Ensure only triggered once
            self.game.playing = False
            self.game.victory = True
            self.game.logger.add(loc("VICTORY_TEXT"))
            self.game.sounds.play('levelup')
            
            from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS
            if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
                print(f"[DEBUG] [LevelManager] VICTORY! Final Score: {self.game.score} | Level: {self.game.level} | Time: {self.game.session_time:.1f}s") 

    def level_up(self, now):
        self.timer.start() # Reset timer
        self.game.level += 1
        
        # Scaling Logic
        if not self.game.progressive:
            # Classic Discrete Scaling
            self.game.spawn_rate = max(SPAWN_MIN_RATE, self.game.spawn_rate - SPAWN_RATE_DECAY)
            self.game.zombie_speed_mult += SPAWN_SPEED_INCREMENT
            
        self.game.logger.add(loc("LOG_LEVEL_UP").format(self.game.level))
        self.game.sounds.play('levelup')
        
        from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS
        if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
            print(f"[DEBUG] [LevelManager] LEVEL UP: {self.game.level} | SpawnRate: {self.game.spawn_rate:.0f}ms | SpeedMult: {self.game.zombie_speed_mult:.2f} | HP: {self.game.hp_mult:.2f} | DMG: {self.game.dmg_mult:.2f}")
        
        # Boss Spawns
        if self.game.progressive:
            # Infinite Mode: Periodic Bosses
            if self.game.level % 10 == 0:
                self.game.spawner.spawn_boss('hive')
            elif self.game.level % 5 == 0:
                self.game.spawner.spawn_boss('goliath')
        else:
            # Classic Mode: Fixed Levels
            if self.game.level == BOSS_LEVEL_GOLIATH:
                self.game.spawner.spawn_boss('goliath')
            elif self.game.level == BOSS_LEVEL_HIVE:
                self.game.spawner.spawn_boss('hive')
        
        # Standard Progression Victory (Fallback)
        if not self.game.progressive and self.game.level > MAX_LEVELS:
            self.trigger_victory()

    def force_level(self, level):
        """
        Force the game to a specific level (for Debug/AutoPlay).
        Adjusts difficulty parameters to match.
        """
        self.game.level = level
        self.game.logger.add(f"Level Forced to {level}")
        
        # Approximate scaling for context
        # This ensures bosses aren't fighting a Level 1 player with Level 1 stats
        self.game.current_difficulty = 1.0 + (level * 0.1) # Rough approximation
        
        # Trigger updates if needed
        # self.level_up(pygame.time.get_ticks()) # Too side-effect heavy?
        # Just set stats manually or rely on progressive logic update
        
        
        from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS
        if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
             print(f"[DEBUG] [LevelManager] FORCED LEVEL: {level}")
             
        # Trigger Boss Spawns if applicable
        if not self.game.progressive:
            if level == BOSS_LEVEL_GOLIATH: # 5
                self.game.spawner.spawn_boss('goliath')
            elif level == BOSS_LEVEL_HIVE: # 10
                self.game.spawner.spawn_boss('hive')
        else:
             # Progressive Logic for Bosses
             if level % 10 == 0:
                 self.game.spawner.spawn_boss('hive')
             elif level % 5 == 0:
                 self.game.spawner.spawn_boss('goliath')
