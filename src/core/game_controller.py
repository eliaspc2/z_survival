import pygame
import sys
import os
import random
import math
import hashlib

# Import settings as module to avoid wildcards
from src.settings import display
from src.settings.ui import AIM_U_OFFSET, AIM_LINE_LENGTH, IMG_START_SCREEN, IMG_GAME_OVER, IMG_VICTORY
from src.settings import ui
from src.localization import loc

# Utils and Managers
from src.utils.paths import get_root_dir
from src.managers.asset_manager import AssetManager

# Systems
from src.core.render.camera import Camera
from src.core.render.render_system import RenderSystem
from src.core.render.render_context import RenderContext
from src.ui.ui import UIManager

from src.core.input.human_input import HumanInputController
from src.managers.collision_manager import CollisionManager
from src.managers.spawn_manager import SpawnManager
from src.managers.level_manager import LevelManager
from src.managers.log_manager import LogManager
from src.managers.debug_manager import DebugManager
from src.managers.particles import ParticleManager
from src.managers.sound_manager import SoundManager
from src.settings.debug import DEBUG_AUTOPLAY_MODE

# Logic
from src.core.game_logic import GameLogic
from src.managers.data.data_manager import DataManager

# Entities (needed for init)
from src.entities.player.player import Player

from src.core.game_init import init_pygame, init_globals, load_icon

class Game:
    """
    Main Game Orchestrator.
    
    Refactored to minimize "God Object" responsibilities.
    Delegates Rendering, Audio, Logic, and now Input to dedicated systems.
    """
    def __init__(self):
        init_pygame(self)
        init_globals(self)
        
        # Instantiate Managers
        self.assets = AssetManager() # Central asset loader
        
        # Load Icon (now safe)
        load_icon(self)
        
        self.data_manager = DataManager(self)
        self.logger = LogManager()
        self.sounds = SoundManager()
        
        self._load_settings()
        
        self.playing = False # State tracking
        self.running = True  # App lifecycle
        self.next_difficulty = None
        self.next_start_level = None
        
        # Core Systems (Renderer first for input scaling)
        self.renderer = RenderSystem(self.screen, self.canvas)
        
        # Input System Strategy
        if DEBUG_AUTOPLAY_MODE:
            from src.managers.autoplay_controller import AutoPlayController
            self.input = AutoPlayController(self)
            self.autoplay = self.input # Alias for UI compatibility
            print("[System] Input Provider: AutoPlayController")
        else:
            self.input = HumanInputController(self)
            self.autoplay = None
            print("[System] Input Provider: HumanInputController")

        self.debug = DebugManager(self)
        self.ui = UIManager(self)
        self.particles = ParticleManager(self)
        self.collisions = CollisionManager(self)
        self.spawner = SpawnManager(self)
        self.level_manager = LevelManager(self)
        
        self.logic = GameLogic(self)
        
        # New Directional System (Phase 1)
        from src.managers.direction_manager import DirectionManager
        self.direction_manager = DirectionManager(self)

        # Audio Init
        self.sounds.set_music_volume(self.init_vol_music)
        self.sounds.set_sfx_volume(self.init_vol_sfx)
        self.sounds.play_music()
        
        # Restore Background and Splash (Compatibility)
        try:
            self.background = self.assets.get_image("ui/background.png")
            self.bg_rect = self.background.get_rect()
            # Splash Screens (using settings constants)
            self.splash_start = self.assets.get_image(ui.IMG_START_SCREEN)
            self.splash_gameover = self.assets.get_image(ui.IMG_GAME_OVER)
            self.splash_victory = self.assets.get_image(ui.IMG_VICTORY)
        except Exception as e:
            print(f"Warning: Failed to ensure splash assets: {e}")
            self.background = None
            self.bg_rect = pygame.Rect(0,0,0,0)
            
    def _load_settings(self):
        """Load initial settings from DataManager."""
        self.init_vol_music = self.data_manager.get_vol_music()
        self.init_vol_sfx = self.data_manager.get_vol_sfx()
        self.last_difficulty = self.data_manager.data['preferences'].get('last_difficulty', 2)

    def new_game(self, difficulty=None, start_level=1):
        """Start a fresh session."""
        
        # Check for queued overrides (Autoplay persistence)
        if self.next_difficulty is not None:
            difficulty = self.next_difficulty
            self.next_difficulty = None
        
        if self.next_start_level is not None:
             start_level = self.next_start_level
             self.next_start_level = None
             
        # Allow override (AutoPlay)
        if difficulty:
            self.last_difficulty = difficulty
            
        if self.pending_session:
            self._init_new_game_state(start_level)
            self.logic.restore_session(self.pending_session)
            self.pending_session = None
        else:
            self.data_manager.update_stats(runs=1)
            self._init_new_game_state(start_level)
            # If overridden, apply immediately
            if difficulty:
                self.apply_difficulty(difficulty)

        self.run()

    def _init_new_game_state(self, start_level=1):
        """Helper to reset game state to defaults."""
        self.score = 0
        self.level = 1 # We set to 1 initially, then force_level applies specific logic if needed
        self.logger.clear()
        self.level_manager.last_level_up = pygame.time.get_ticks() 
        if self.progressive:
            self.spawn_rate = 1200
            self.zombie_speed_mult = 0.9
            
        # Sprite Groups
        self.all_sprites = pygame.sprite.Group()
        self.zombies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.spits = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        # Create Player
        self.player = Player(self, display.WIDTH / 2, display.HEIGHT / 2)
        self.all_sprites.add(self.player)

        # Timers
        self.last_spawn = pygame.time.get_ticks() - self.spawn_rate
        
        # Force Level Logic (Triggers Bosses/Scaling)
        if start_level > 1:
             self.level_manager.force_level(start_level)
             
        # Reset Input Provider internal state if needed
        # (AutoPlay might check duration from new_game start?)
        if DEBUG_AUTOPLAY_MODE and hasattr(self.input, 'reset_for_new_mode'):
             # We rely on AutoPlay controlling the call to new_game mostly.
             pass

    def run(self):
        """The Game Loop."""
        self.playing = True
        while self.playing:
            self.dt = self.clock.tick(display.FPS) / 1000.0
            self.session_time += self.dt
            
            # 1. Process Input Provider Events
            self.input.process_events()
            
            # 2. Update Game State
            if self.input.is_pause_requested():
                self.ui.menus.show_pause_screen(self.canvas)
                # After pause menu returns...
                if not self.playing: break # User might have quit to menu
                
                # Reset DT to prevent jump after pause
                self.dt = 0
                self.clock.tick(display.FPS)
            
            self.update()
            
            # 3. Draw
            self.draw()
            
        # End of session flush
        self.data_manager.update_stats(time_add=self.session_time)
        self.session_time = 0.0

    def shoot(self):
        """Command the player to fire."""
        self.logic.shoot()

    def update(self):
        """Update state."""
        
        # Update AutoPlay AI Logic if active
        if DEBUG_AUTOPLAY_MODE and hasattr(self.input, 'update'):
             self.input.update(self.dt)
             
        self.logic.update(self.dt)
        self.direction_manager.update()
        self.ui.update(self.dt)

    def draw(self):
        """
        Render the frame.
        """
        # Calculate Aim End Point in WORLD SPACE
        camera_offset = self.camera.get_offset()
        aim_start = self.player.rect.center
        
        # Use Input Provider for Aim Data
        # But Player also tracks 'using_mouse'.
        # Let's rely on Input Provider?
        # Problem: Player 'using_mouse' affects rotation logic inside Player.update.
        # Here we just want to know where to draw the Aim Line.
        
        # If Player is using mouse (or AutoPlay simulating it):
        is_mouse = self.input.get_aim_data_is_mouse()
        
        if is_mouse:
            # Mouse is on Layer 0 (Canvas). World = Mouse - Offset
            mx, my = self.input.get_aim_position() # Uses Renderer or Raw? 
            # If Human, calls Renderer. If AutoPlay, calls raw screen pos.
            # We assume get_aim_position returns SCREEN coordinates.
            aim_end = (mx - camera_offset.x, my - camera_offset.y)
        else:
            # Keyboard calculation based on Player Rotation
            rad = math.radians(self.player.rot)
            dist = 1000
            aim_end = (
                aim_start[0] + math.cos(rad) * dist,
                aim_start[1] + math.sin(rad) * dist
            )

        # Create Context
        ctx = RenderContext(
            offset=camera_offset,
            background=self.background if hasattr(self, 'background') else None,
            bg_rect=self.bg_rect if hasattr(self, 'bg_rect') else None,
            sprites=self.all_sprites,
            aim_start=aim_start,
            aim_end=aim_end,
            ui_manager=self.ui,
            debug_manager=self.debug,
            debug_active=self.debug_mode
        )
        
        self.renderer.draw(ctx)

    def apply_difficulty(self, diff):
        """Apply difficulty settings."""
        self.logic.apply_difficulty(diff)
        
    def save_data(self):
        """Save settings and highscore."""
        if not self.cheated:
            self.data_manager.set_highscore(self.last_difficulty, self.score)
        
        self.data_manager.set_volume(self.sounds.vol_music, self.sounds.vol_sfx)

    def save_session(self):
        """Save active session."""
        self.data_manager.update_stats(time_add=self.session_time)
        self.session_time = 0.0
        state = self.logic.capture_session()
        self.data_manager.save_session(state)
        self.logger.add("Game Saved!")

    def load_session(self):
        """Load session."""
        state = self.data_manager.load_session()
        if state:
            self.pending_session = state
            self.logger.add("Session Loaded.")
        else:
            print("[Game] No session to load.")

    # Getters for backwards compatibility (if needed by subsystems)
    def get_mouse_pos(self):
        return self.renderer.get_mouse_pos()
    
    def get_scale_info(self):
        return self.renderer.get_scale_info()
    
    @property
    def highscore(self):
        return self.data_manager.get_highscore(self.last_difficulty)

    def get_aim_line_end(self) -> pygame.math.Vector2:
        """
        Calculate the exact screen-space coordinates of the visual aim indicator tip.
        Used by DirectionManager to anchor the directional triangle.
        
        Returns:
            Vector2: Screen position (x, y).
        """
        # 1. Get Player Screen Position
        if not hasattr(self, 'player') or not self.player:
            return pygame.math.Vector2(0, 0)
            
        offset = self.camera.get_offset()
        player_screen = self.player.pos + offset
        
        # 2. Determine Angle
        angle = 0.0
        
        # If using Mouse (Human or simulated)
        if self.input.get_aim_data_is_mouse():
            # Mouse Pos is Canvas/Screen Space
            mx, my = self.input.get_aim_position()
            target_screen = pygame.math.Vector2(mx, my)
            
            # Vector from PlayerScreen to MouseScreen
            direction = target_screen - player_screen
            angle = math.atan2(direction.y, direction.x)
        else:
            # Keyboard Rotation
            angle = math.radians(self.player.rot)
            
        # 3. Calculate Tip Position matching UIManager.draw_aim_line logic
        # start_pos + normalized_vector * (OFFSET + LENGTH)
        distance = AIM_U_OFFSET + AIM_LINE_LENGTH
        
        tip_x = player_screen.x + math.cos(angle) * distance
        tip_y = player_screen.y + math.sin(angle) * distance
        
        return pygame.math.Vector2(tip_x, tip_y)
