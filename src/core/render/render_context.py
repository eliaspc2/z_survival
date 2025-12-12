from dataclasses import dataclass, field
import pygame
from typing import Tuple, Optional, Any

@dataclass
class RenderContext:
    """
    Data Transfer Object (DTO) containing all necessary information
    for the RenderSystem to draw a single frame.
    Resolves the 'View Coupling' anti-pattern.
    """
    # Camera
    offset: pygame.math.Vector2
    
    # World
    background: Optional[pygame.Surface]
    bg_rect: Optional[pygame.Rect]
    sprites: pygame.sprite.Group
    
    # Player / Gameplay Visuals
    aim_start: Tuple[float, float]
    aim_end: Tuple[float, float]
    
    # Sub-systems (Managers) - passed to allow them to draw themselves
    ui_manager: Any
    debug_manager: Any
    
    # State flags
    debug_active: bool = False
    paused: bool = False
