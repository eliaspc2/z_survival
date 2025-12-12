import sys
import os
import pygame
import math

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.settings import display

def verify_render():
    pygame.init()
    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Visual Verification: Radial Portals")
    clock = pygame.time.Clock()
    
    # Mock Data
    center = pygame.math.Vector2(WIDTH/2, HEIGHT/2)
    radius = 350
    color = (255, 0, 0)
    
    running = True
    angle_accum = 0.0
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        screen.fill((20, 20, 20)) # Dark BG
        
        # Draw Awareness Circle
        pygame.draw.circle(screen, (50, 50, 50), (int(center.x), int(center.y)), radius, 1)
        
        # Simulate Enemy Orbiting
        angle_accum += 1
        rad = math.radians(angle_accum)
        
        # Enemy is far away (Radius + 200)
        dist = radius + 200
        enemy_pos_screen = center + pygame.math.Vector2(math.cos(rad), math.sin(rad)) * dist
        
        # Calculate Logic (Copied from DirectionManager)
        direction = enemy_pos_screen - center
        direction = direction.normalize()
        edge_point = center + direction * radius
        
        # Calculate Proximity
        dist_beyond = dist - radius
        proximity_range = 500
        proximity = max(0.0, min(1.0, 1.0 - (dist_beyond / proximity_range)))
        
        # Draw Logic (Copied from UI)
        MIN_SIZE = 12
        MAX_SIZE = 32
        size = MIN_SIZE + (MAX_SIZE - MIN_SIZE) * proximity
        
        # Rotation
        ui_dir = edge_point - center
        angle = math.degrees(math.atan2(ui_dir.y, ui_dir.x))
        rotation = -angle - 90
        
        # Surface
        w = int(size)
        h = 6
        surface = pygame.Surface((w, h), pygame.SRCALPHA)
        surface.fill(color)
        
        rotated_surface = pygame.transform.rotate(surface, rotation)
        new_rect = rotated_surface.get_rect(center=(edge_point.x, edge_point.y))
        
        screen.blit(rotated_surface, new_rect)
        
        # Draw Text
        font = pygame.font.SysFont("Arial", 20)
        text = font.render(f"P: {edge_point} Rot: {rotation:.1f}", True, (255, 255, 255))
        screen.blit(text, (10, 10))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    verify_render()
