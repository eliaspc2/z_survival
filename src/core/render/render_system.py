import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.core.render.render_context import RenderContext
from src.entities.base.enemy import Enemy

class RenderSystem:
    """
    Handles all rendering operations for the game.
    Decoupled from the Game logic class.
    """
    def __init__(self, screen: pygame.Surface, canvas: pygame.Surface):
        self.screen = screen
        self.canvas = canvas

    def get_scale_info(self):
        """
        Calculate the scaling factor and offsets for letterboxing.
        Returns: (scale, offset_x, offset_y, new_w, new_h)
        """
        win_w, win_h = self.screen.get_size()
        scale = min(win_w / WIDTH, win_h / HEIGHT)
        new_w = int(WIDTH * scale)
        new_h = int(HEIGHT * scale)
        offset_x = (win_w - new_w) // 2
        offset_y = (win_h - new_h) // 2
        return scale, offset_x, offset_y, new_w, new_h

    def get_mouse_pos(self) -> tuple:
        """
        Convert actual screen mouse coordinates to logical game canvas coordinates.
        """
        mx, my = pygame.mouse.get_pos()
        scale, offset_x, offset_y, _, _ = self.get_scale_info()
        # Avoid division by zero if scale is somehow 0 (minimized window)
        if scale == 0: return (0, 0)
        
        canvas_x = (mx - offset_x) / scale
        canvas_y = (my - offset_y) / scale
        return (canvas_x, canvas_y)

    def render_screen(self):
        """
        Final draw step: Scales the logical canvas and blits it to the actual screen.
        """
        scale, offset_x, offset_y, new_w, new_h = self.get_scale_info()
        scaled_canvas = pygame.transform.scale(self.canvas, (new_w, new_h))
        self.screen.fill(BLACK)
        self.screen.blit(scaled_canvas, (offset_x, offset_y))
        pygame.display.flip()

    def draw(self, ctx: RenderContext):
        """
        Render the scene onto the Logical Canvas using data from RenderContext.
        """
        # 1. Background
        if ctx.background and ctx.bg_rect:
            # Tiling background handling could be here, or simpler:
            # Assuming ctx.background is the full styled background
            # The original code acted as if background might need tiling or was single big image?
            # Original: for x in range...
            # Let's keep original tiling logic if bg_rect is small, or just blit if big.
            bg_w = ctx.bg_rect.width
            bg_h = ctx.bg_rect.height
            if bg_w > 0 and bg_h > 0:
                for x in range(0, WIDTH, bg_w):
                    for y in range(0, HEIGHT, bg_h):
                        self.canvas.blit(ctx.background, (x + ctx.offset.x, y + ctx.offset.y))
        else:
            self.canvas.fill(BGCOLOR)

        # 2. Aim Line
        self._draw_aim_line(ctx)

        # 3. Entities
        for sprite in ctx.sprites:
            # Polymorphic Glow
            if hasattr(sprite, 'draw_glow'):
                sprite.draw_glow(self.canvas, ctx.offset)

            # Sprite Draw
            # Ensure sprite has rect and image
            if hasattr(sprite, 'image') and hasattr(sprite, 'rect'):
                draw_pos = (sprite.rect.x + ctx.offset.x, sprite.rect.y + ctx.offset.y)
                self.canvas.blit(sprite.image, draw_pos)
            
            # Health Bars (Delegate to UI via Context)
            if isinstance(sprite, Enemy):
                ctx.ui_manager.draw_enemy_health(self.canvas, sprite, ctx.offset)

        # 4. UI & Debug
        ctx.ui_manager.draw_world_ui(self.canvas, ctx.offset)
        ctx.ui_manager.draw_hud(self.canvas)
        
        if ctx.debug_manager:
            ctx.debug_manager.draw(self.canvas)
        
        # 5. Final Render
        self.render_screen()

    def _draw_aim_line(self, ctx: RenderContext):
        """Helper to draw the player's aim line."""
        start = ctx.aim_start
        end = ctx.aim_end
        
        # Adjust start for camera
        start_draw = (start[0] + ctx.offset.x, start[1] + ctx.offset.y)
        
        # Adjust end: 
        # If using mouse, ctx.aim_end is already likely in world coords or screen coords?
        # Original: 
        # if using_mouse: aim_end = get_mouse_pos() (Canvas coords)
        # else: calculated from rotation (World coords?)
        # 
        # Let's assume RenderContext provides aiming coordinates in WORLD SPACE.
        # So we need to apply offset to both.
        # BUT: get_mouse_pos() returns Canvas Coords (screen space relative to canvas).
        # The Player is in World Space.
        
        # If aim_end is Mouse Pos (Canvas Space), we DON'T add offset.
        # If aim_end is calculated target (World Space), we DO add offset.
        # This ambiguity is why DTOs are good. Let's fix it in Game class later to provide standardized data.
        # For now, let's assume ctx.aim_end comes as "Draw Coordinates" (Canvas Space).
        
        # Wait, if I'm rotating with keyboard, I calculate world end point.
        # If I'm using mouse, I have canvas end point.
        # I should probably standardize on World Space in the DTO?
        # No, the renderer draws on Canvas.
        # The start point (Player Center) is World Space. So it needs Offset.
        # The end point:
        #   - Mouse: IS Canvas Space.
        #   - Keyboard: IS World Space (needs offset).
        
        # To simplify RenderSystem, let's assume aim_end is passed IN CANVAS SPACE (Draw Coords).
        # The Game logic will handle the conversion before filling the DTO.
        
        ctx.ui_manager.draw_aim_line(self.canvas, start_draw, ctx.aim_end)
