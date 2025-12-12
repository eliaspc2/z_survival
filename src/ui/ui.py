import pygame
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc


# Need to check `ui.py` imports carefully.

from src.settings.debug import SHOW_ZOMBIE_COUNTDOWN
from src.ui.menus.menus import MenuManager
from src.ui.hud.header import Header
from src.ui.hud.footer import Footer
from src.ui.hud.floating_text import FloatingText

class UIManager:
    """
    Manages the Graphical User Interface (GUI).
    """
    def __init__(self, game):
        self.game = game
        self.font_name = pygame.font.match_font(FONT_NAME)
        self.menus = MenuManager(game, self)
        self.header = Header(game, self)
        self.footer = Footer(game, self)

        self.flash_alpha = 0
        self.flash_color = (255, 0, 0)
        self.fonts = {} # Cache for fonts
        # Use simple list for now, or new DamageManager
        from src.ui.damage_indicator import DamageTextManager
        self.damage_manager = DamageTextManager()
        self.floating_texts = []

    def trigger_flash(self, color=(255, 0, 0)):
        """
        Trigger a full-screen flash effect (e.g. Red for damage).
        """
        self.flash_alpha = FLASH_INITIAL_ALPHA
        self.flash_color = color
        
    def draw_flash(self, screen):
        """
        Render the flash overlay if active (fading out).
        """
        if self.flash_alpha > 0:
            flash_surf = pygame.Surface((WIDTH, HEIGHT))
            flash_surf.fill(self.flash_color)
            flash_surf.set_alpha(self.flash_alpha)
            screen.blit(flash_surf, (0, 0))
            self.flash_alpha = max(0, self.flash_alpha - FLASH_FADE_SPEED) # Fade out speed

    def draw_text(self, screen, text, size, color, x, y, align="center"):
        """
        Utility to render text with specific alignment.
        
        Args:
            screen: Target surface.
            text: String to render.
            size: Font size.
            color: Font color.
            x, y: Coordinates.
            align: 'center' or 'left'.
        """

        if size not in self.fonts:
             self.fonts[size] = pygame.font.Font(self.font_name, size)
        font = self.fonts[size]
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if align == "center":
            text_rect.midtop = (x, y)
        elif align == "center_center":
            text_rect.center = (x, y)
        elif align == "left":
            text_rect.topleft = (x, y)
        screen.blit(text_surface, text_rect)
        return text_rect

    def draw_glow(self, screen, pos, color, radius):
        """
        Draw a radial glow effect at the specified position.
        Uses two alpha-blended circles for a gradient look.
        """
        glow_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*color, GLOW_OUTER_ALPHA), (radius, radius), radius)
        pygame.draw.circle(glow_surf, (*color, GLOW_INNER_ALPHA), (radius, radius), int(radius * GLOW_INNER_SCALE))
        screen.blit(glow_surf, (pos[0] - radius, pos[1] - radius))

    def draw_aim_line(self, screen, start_pos, end_pos):
        """
        Draw a visual indicator for the aim direction (Mouse or Keyboard rot).
        """
        # Draw a short indicator "dash" showing shoot direction
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        
        angle = math.atan2(dy, dx)
        
        # Distance from center to start drawing (just outside player sprite)
        offset_start = AIM_U_OFFSET 
        length = AIM_LINE_LENGTH # Length of the dash
        
        start_x = start_pos[0] + math.cos(angle) * offset_start
        start_y = start_pos[1] + math.sin(angle) * offset_start
        
        end_x = start_pos[0] + math.cos(angle) * (offset_start + length)
        end_y = start_pos[1] + math.sin(angle) * (offset_start + length)
        
        # Draw wider line for better visibility
        pygame.draw.line(screen, YELLOW, (start_x, start_y), (end_x, end_y), 3)

    def draw_directional_triangle(self, screen, pos, angle):
        """
        Draw a small, solid triangle pointing in 'angle' direction.
        
        Args:
            screen: Surface to draw on.
            pos: Vector2 center/origin position (Screen Space).
            angle: Rotation in degrees.
        """
        # Configuration
        size = 10 
        color = YELLOW # Solid Yellow
        
        # Calculate vertices relative to origin (0,0) facing Right (0 deg)
        # Tip at (size, 0), Base at (-size, -size/2) and (-size, size/2)
        v1 = pygame.math.Vector2(size, 0)
        v2 = pygame.math.Vector2(-size * 0.5, -size * 0.5)
        v3 = pygame.math.Vector2(-size * 0.5, size * 0.5)
        
        # Rotate vertices
        v1 = v1.rotate(angle)
        v2 = v2.rotate(angle)
        v3 = v3.rotate(angle)
        
        # Translate to position
        points = [
            (pos.x + v1.x, pos.y + v1.y),
            (pos.x + v2.x, pos.y + v2.y),
            (pos.x + v3.x, pos.y + v3.y)
        ]
        
        pygame.draw.polygon(screen, color, points)

    def draw_edge_marker(self, screen, pos, side, proximity, color):
        """
        Draw a dynamic 'portal' marker aligned to the viewport edge.
        Size scales with proximity.
        Always axis-aligned (Horizontal or Vertical).
        """
        if not pos: return

        # Configuration
        MIN_SIZE = 12 
        MAX_SIZE = 32
        THICKNESS = 6
        SAFE_MARGIN = 5 # Small visual offset from the absolute edge
        
        # Calculate Size
        length = MIN_SIZE + (MAX_SIZE - MIN_SIZE) * proximity
        
        # Determine Dimensions and Position based on Side
        if side in ["top", "bottom"]:
            # Horizontal Bar
            w = int(length)
            h = THICKNESS
            
            # Position centered on X, clamped to Y
            draw_x = pos.x - (w / 2)
            
            if side == "top":
                draw_y = pos.y + SAFE_MARGIN
            else: # bottom
                draw_y = pos.y - THICKNESS - SAFE_MARGIN
                
        else: # left, right
            # Vertical Bar
            w = THICKNESS
            h = int(length)
            
            # Position centered on Y, clamped to X
            draw_y = pos.y - (h / 2)
            
            if side == "left":
                draw_x = pos.x + SAFE_MARGIN
            else: # right
                draw_x = pos.x - THICKNESS - SAFE_MARGIN
                
        # Draw
        rect = pygame.Rect(draw_x, draw_y, w, h)
        pygame.draw.rect(screen, color, rect)
        
        # Optional: Glow or Border
        # pygame.draw.rect(screen, WHITE, rect, 1)

    def draw_hud(self, screen):
        """
        Render all Static UI components (Header, Footer, Boss Bars).
        """
        self.draw_flash(screen)
        self.header.draw(screen)
        self.footer.draw(screen)
        self.footer.draw(screen)
        
        # Directional Triangle (Phase 3 - Persistence Fix)
        # Respect Global Toggle
        if SHOW_DIRECTIONAL_INDICATORS and self.game.direction_manager and self.game.direction_manager.closest_enemy:
             # Always show if enemy exists (as per Persistence Fix prompt)
             # if not self.game.direction_manager.is_on_screen: <--- REMOVED
             
             # Calculate Orbit Position
             if hasattr(self.game, 'player') and self.game.player:
                 offset = self.game.camera.get_offset()
                 player_screen = self.game.player.pos + offset
                 
                 # Angle and Vector (Use Smoothed Angle)
                 angle = self.game.direction_manager.smoothed_angle
                 rad_angle = math.radians(angle)
                 
                 # Use Aim Length as Radius
                 radius = AIM_U_OFFSET + AIM_LINE_LENGTH
                 
                 # Calculate position
                 tri_x = player_screen.x + math.cos(rad_angle) * radius
                 tri_y = player_screen.y + math.sin(rad_angle) * radius
                 
                 self.draw_directional_triangle(screen, pygame.math.Vector2(tri_x, tri_y), angle)

             # Phase 4 (Task O/P): UI-Owned Edge Markers (Portals)
             # Logic is now fully owned by UI to ensure Playable Area compliance.
             
             # 1. Get Data from DirectionManager
             threat_pos_screen = self.game.direction_manager.primary_threat_screen_pos
             
             # 1b. Get Player Screen Position (Origin)
             if threat_pos_screen and self.game.player:
                 camera_offset = self.game.camera.get_offset()
                 player_screen_pos = self.game.player.pos + camera_offset
                 
                 # 2. Define Playable Viewport
                 # Bounds: Left=0, Right=WIDTH, Top=HEADER, Bottom=HEIGHT-FOOTER
                 viewport_rect = pygame.Rect(0, 
                                           TOP_BAR_HEIGHT, 
                                           WIDTH, 
                                           HEIGHT - TOP_BAR_HEIGHT - FOOTER_HEIGHT)
                 
                 # 3. Check Condition: Is threat OUTSIDE the viewport?
                 if not viewport_rect.collidepoint(threat_pos_screen.x, threat_pos_screen.y):
                     
                     # 4. Project: Player -> Target intersection with Viewport
                     edge_point, side = self.get_viewport_intersection(player_screen_pos, threat_pos_screen, viewport_rect)
                     
                     # 5. Calculate Proximity
                     dist_beyond = threat_pos_screen.distance_to(edge_point)
                     proximity = max(0.0, min(1.0, 1.0 - (dist_beyond / 500.0)))
                     
                     # 6. Draw (Axis Aligned) 
                     # Use Primary Threat Color (set by DM)
                     threat = self.game.direction_manager.primary_threat
                     color = threat.color if hasattr(threat, 'color') else RED
                     
                     self.draw_edge_marker(screen, edge_point, side, proximity, color)

        self.draw_boss_gauge(screen)
        self.draw_autoplay_overlay(screen)

    def get_viewport_intersection(self, origin, target, rect):
        """
        Calculate intersection of Ray(Origin->Target) with Rect edges.
        Returns: (Vector2 hit_point, str side)
        """
        direction = target - origin
        if direction.length() == 0: return origin, "right" # Default
        
        dir_norm = direction.normalize()
        
        # Ray-Box Intersection
        # t = (edge - origin) / dir
        
        min_t = float('inf')
        hit_point = target # Fallback
        hit_side = "right" # Fallback
        
        # 1. Check Left (x = rect.left)
        if dir_norm.x != 0:
            t = (rect.left - origin.x) / dir_norm.x
            if t > 0:
                y = origin.y + dir_norm.y * t
                if rect.top <= y <= rect.bottom:
                    if t < min_t:
                        min_t = t
                        hit_point = pygame.math.Vector2(rect.left, y)
                        hit_side = "left"

        # 2. Check Right (x = rect.right)
        if dir_norm.x != 0:
            t = (rect.right - origin.x) / dir_norm.x
            if t > 0:
                y = origin.y + dir_norm.y * t
                if rect.top <= y <= rect.bottom:
                    if t < min_t:
                        min_t = t
                        hit_point = pygame.math.Vector2(rect.right, y)
                        hit_side = "right"

        # 3. Check Top (y = rect.top)
        if dir_norm.y != 0:
            t = (rect.top - origin.y) / dir_norm.y
            if t > 0:
                x = origin.x + dir_norm.x * t
                if rect.left <= x <= rect.right:
                    if t < min_t:
                        min_t = t
                        hit_point = pygame.math.Vector2(x, rect.top)
                        hit_side = "top"

        # 4. Check Bottom (y = rect.bottom)
        if dir_norm.y != 0:
            t = (rect.bottom - origin.y) / dir_norm.y
            if t > 0:
                x = origin.x + dir_norm.x * t
                if rect.left <= x <= rect.right:
                    if t < min_t:
                        min_t = t
                        hit_point = pygame.math.Vector2(x, rect.bottom)
                        hit_side = "bottom"
                        
        return hit_point, hit_side

        self.draw_boss_gauge(screen)
        self.draw_autoplay_overlay(screen)

    def draw_boss_gauge(self, screen):
        """
        Draw the large Health Bar for Bosses at the top of the screen.
        """
        boss = None
        for sprite in self.game.zombies:
           if hasattr(sprite, 'boss_type'):
                boss = sprite
                break
       
        if boss:
           # Draw Big Bar
           bar_w = BOSS_BAR_WIDTH
           bar_h = BOSS_BAR_HEIGHT
           x = WIDTH // 2 - bar_w // 2
           y = BOSS_BAR_Y_OFFSET # Below header
           
           pct = max(0, boss.health / boss.max_health)
           fill = int(bar_w * pct)
           outline_rect = pygame.Rect(x, y, bar_w, bar_h)
           fill_rect = pygame.Rect(x, y, fill, bar_h)
           
           pygame.draw.rect(screen, (20,20,20), outline_rect) # BG Dark
           pygame.draw.rect(screen, boss.color, fill_rect) # FG using boss color
           pygame.draw.rect(screen, WHITE, outline_rect, 2) # Border Overlay
           
           # Text
           name = loc("NAME_GOLIATH") if boss.boss_type == 'goliath' else loc("NAME_HIVE")
           self.draw_text(screen, name, HUD_BOSS_NAME_SIZE, WHITE, WIDTH // 2, y - HUD_BOSS_NAME_OFFSET)

    def draw_enemy_health(self, screen, enemy, offset=(0, 0)):
        """
        Draw small floating health bar and explosion timer above enemies.
        """
        # Explosion Countdown
        if (self.game.debug.active or SHOW_ZOMBIE_COUNTDOWN) and hasattr(enemy, 'explode_timer'):
            remaining = max(0, enemy.explode_timer.get_remaining() / 1000)
            color = RED if remaining < ENEMY_TIMER_WARNING else WHITE
            # Apply offset to text position
            tx = enemy.rect.centerx + offset[0]
            ty = enemy.rect.top - ENEMY_TIMER_Y_OFFSET + offset[1]
            self.draw_text(screen, f"{remaining:.1f}", ENEMY_TIMER_FONT_SIZE, color, tx, ty)

        if enemy.health >= enemy.max_health:
            return 
            
        width = int(enemy.rect.width * (enemy.health / enemy.max_health))
        # Apply offset to health bar rects
        bar_x = enemy.rect.left + offset[0]
        bar_y = enemy.rect.top - 5 + offset[1]
        
        bar_rect = pygame.Rect(bar_x, bar_y, width, 5)
        # bg_rect width is full enemy width
        bg_rect = pygame.Rect(bar_x, bar_y, enemy.rect.width, 5)
        
        pygame.draw.rect(screen, RED, bg_rect)
        pygame.draw.rect(screen, GREEN, bar_rect)

    def show_start_screen(self, screen):
        """
        Pass control to MenuManager to show Start Screen.
        """
        self.menus.show_start_screen(screen)
        
    def show_pause_screen(self, screen):
        """
        Pass control to MenuManager to show Pause Screen.
        """
        self.menus.show_pause_screen(screen)

    def show_go_screen(self, screen):
        """
        Pass control to MenuManager to show Game Over Screen.
        """
        self.menus.show_go_screen(screen)
        
    def show_victory_screen(self, screen):
        """
        Pass control to MenuManager to show Victory Screen.
        """
        self.menus.show_victory_screen(screen)

    def add_floating_text(self, text, x, y, size=20, color=RED):
        """Spawn a new floating text element."""
        self.floating_texts.append(FloatingText(text, x, y, size, color))

    def update(self, dt):
        """Update active UI elements."""
        for ft in self.floating_texts:
            ft.update(dt)
        self.floating_texts = [ft for ft in self.floating_texts if ft.is_alive()]
        
        # Update Damage Popups
        self.damage_manager.update(dt)

    def draw_autoplay_overlay(self, screen):
        """Draw text "DEMO: [Context]" in Bottom Right."""
        from src.settings.debug import DEBUG_AUTOPLAY_MODE, DEBUG_AUTOPLAY_LOG
        if not DEBUG_AUTOPLAY_MODE:
             return
             
        # Get Context String from Controller
        context = self.game.autoplay.get_demo_context()
        if not context:
             return
             
        # Draw Background Box for visibility
        size = 20 # Hardcoded or use MENU_SMALL_TEXT_SIZE
        font = self.fonts.get(size, pygame.font.Font(self.font_name, size))
        text_surf = font.render(context, True, YELLOW)
        text_rect = text_surf.get_rect()
        
        # Position: Bottom Right, above Footer
        # Footer is FOOTER_HEIGHT tall.
        margin = 10
        x = WIDTH - text_rect.width - margin
        y = HEIGHT - FOOTER_HEIGHT - text_rect.height - margin
        
        text_rect.topleft = (x, y)
        
        # Draw semi-transparent background
        bg_rect = text_rect.inflate(10, 10)
        s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180)) # Dark box
        screen.blit(s, bg_rect.topleft)
        
        # Draw Text
        screen.blit(text_surf, text_rect)

    def draw_world_ui(self, screen, offset):
        """Render UI elements that live in world space (require camera offset)."""
        for ft in self.floating_texts:
            ft.draw(screen, offset)
            
        # Draw Damage Popups
        self.damage_manager.draw(screen, offset)

