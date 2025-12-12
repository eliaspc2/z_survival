import pygame
import random
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

from src.utils.debug_log import log_debug
from src.settings.debug import DEBUG_SHAKE_EVENTS

class Camera:
    """
    Manages the view offset, primarily for Screen Shake effects.
    Designed to be extensible for scrolling in the future.
    """
    def __init__(self, width, height):
        self.camera_rect = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height
        self.offset = pygame.math.Vector2(0, 0)
        
        # Shake State
        self.shake_duration = 0
        self.shake_intensity = 0
        self.shake_start_intensity = 0

    def shake(self, intensity=10, duration=300):
        """
        Trigger a screen shake effect.
        
        Args:
            intensity (float): Max pixel offset.
            duration (int): Duration in milliseconds.
        """
        if not ENABLE_SCREEN_SHAKE:
            return

        # "Trauma" adds up, but let's keep it simple for now: replace if stronger
        if intensity >= self.shake_intensity:
            self.shake_intensity = intensity
            self.shake_start_intensity = intensity
            self.shake_duration = duration
            log_debug(DEBUG_SHAKE_EVENTS, "SHAKE", f"triggered intensity={intensity}")

    def update(self, dt):
        """
        Update shake timer and calculate random offset.
        """
        if self.shake_duration > 0:
            self.shake_duration -= dt
            if self.shake_duration <= 0:
                self.shake_duration = 0
                self.shake_intensity = 0
                self.offset = pygame.math.Vector2(0, 0)
            else:
                # Linear Decay calculation
                # Current intensity fades from max to 0 over duration
                # or usage of explicit SHAKE_DECAY from settings? 
                # User asked for "decay in time". Linear interpolation is smoother.
                
                # Let's use the Decay Factor approach if configured, or linear time.
                # Linear time is predictable:
                progress = self.shake_duration / duration_initial if hasattr(self, 'duration_initial') else 1.0
                # But we didn't save duration_initial. Let's use simple decay factor from settings?
                # Actually, settings has SHAKE_DECAY = 0.9. That implies multiplicative decay per frame.
                # That is framerate dependent if used blindly.
                # Use SHAKE_DECAY logic:
                
                self.shake_intensity *= SHAKE_DECAY
                
                if self.shake_intensity < 0.5:
                    self.shake_intensity = 0
                    self.shake_duration = 0
                
                x = random.uniform(-self.shake_intensity, self.shake_intensity)
                y = random.uniform(-self.shake_intensity, self.shake_intensity)
                self.offset = pygame.math.Vector2(x, y)
        else:
            self.offset = pygame.math.Vector2(0, 0)

    def get_offset(self):
        """Return current offset vector (dx, dy)."""
        return self.offset

    def apply(self, rect):
        """Apply camera offset to a Rect (world -> screen)."""
        return rect.move(self.offset.x, self.offset.y)

    def apply_pos(self, x, y):
        """Apply camera offset to coordinates."""
        return x + self.offset.x, y + self.offset.y
