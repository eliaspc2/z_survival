import pygame
from src.core.input.input_provider import InputProvider
from src.settings.gameplay import PLAYER_SPEED
from src.settings.debug import INVERT_MOUSE_BUTTONS

class HumanInputController(InputProvider):
    """
    Handles input from Keyboard and Mouse for a Human player.
    """
    def __init__(self, game):
        self.game = game
        self.mouse_pos = (0, 0)
        self.using_mouse = True
        
        # State tracking for single-frame actions (like menu navigation)
        self.last_key_states = {}
        
            
    def get_movement_vector(self) -> pygame.math.Vector2:
        vel = pygame.math.Vector2(0, 0)
        keys = pygame.key.get_pressed()
        
        # Keyboard WASD / Arrows
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            vel.x = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            vel.x = 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            vel.y = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            vel.y = 1
            
        # Click-to-Move Logic
        # (Simplified: if Right Click held, move towards mouse)
        mouse_buttons = pygame.mouse.get_pressed()
        move_btn_idx = 2 # Right Click
        if INVERT_MOUSE_BUTTONS:
            move_btn_idx = 0
            
        if mouse_buttons[move_btn_idx]:
             # We need to access current player pos to know direction.
             # Ideally Input shouldn't know about Player, but Click-to-Move requires it.
             # We can access via self.game.player
             if self.game.player:
                 target_pos = pygame.math.Vector2(self.game.renderer.get_mouse_pos())
                 current_pos = self.game.player.pos
                 direction = target_pos - current_pos
                 if direction.length() > 10: # Deadzone
                    vel = direction.normalize()
        
        if vel.length() > 0:
            vel = vel.normalize()
            
        return vel

    def get_aim_position(self):
        return self.game.renderer.get_mouse_pos()
    
    def get_aim_data_is_mouse(self) -> bool:
        return self.using_mouse

    def should_fire(self) -> bool:
        # Check Mouse
        mouse_buttons = pygame.mouse.get_pressed()
        shoot_btn = 0 # Left Click
        if INVERT_MOUSE_BUTTONS:
            shoot_btn = 2 # Right
            
        if mouse_buttons[shoot_btn]:
            self.using_mouse = True
            return True
        
        # Check Spacebar
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.using_mouse = False # Switched to keyboard
            return True
            
        return False
        
    def should_dash(self) -> bool:
        keys = pygame.key.get_pressed()
        return keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_q]

    def should_pulse(self) -> bool:
        keys = pygame.key.get_pressed()
        return keys[pygame.K_e]



    # Refined process_events to store triggers
    def process_events(self):
        self.triggered_actions = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game.playing = False
                self.game.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                if abs(event.rel[0]) > 2 or abs(event.rel[1]) > 2:
                    self.using_mouse = True
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    self.triggered_actions.append("PAUSE")
                # Store navigation keys
                if event.key in [pygame.K_UP, pygame.K_w]:
                    self.triggered_actions.append("UP")
                if event.key in [pygame.K_DOWN, pygame.K_s]:
                    self.triggered_actions.append("DOWN")
                if event.key in [pygame.K_LEFT, pygame.K_a]:
                    self.triggered_actions.append("LEFT")
                if event.key in [pygame.K_RIGHT, pygame.K_d]:
                    self.triggered_actions.append("RIGHT")
                if event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    self.triggered_actions.append("SELECT")
            
            elif event.type == pygame.MOUSEBUTTONUP:
                 if event.button == 1:
                     self.triggered_actions.append("SELECT")
    
    def is_pause_requested(self) -> bool:
        return "PAUSE" in getattr(self, "triggered_actions", [])

    def get_menu_action(self, options=None, selected_index=0):
        actions = getattr(self, "triggered_actions", [])
        if "UP" in actions: return "UP"
        if "DOWN" in actions: return "DOWN"
        if "LEFT" in actions: return "LEFT"
        if "RIGHT" in actions: return "RIGHT"
        if "SELECT" in actions: return "SELECT"
        return "NONE"

    def get_rotation_direction(self) -> float:
        keys = pygame.key.get_pressed()
        direction = 0.0
        if keys[pygame.K_COMMA]:
            direction -= 1.0
        if keys[pygame.K_PERIOD]:
            direction += 1.0
        
        # Update using_mouse flag if keys used
        if direction != 0.0:
            self.using_mouse = False
            
        return direction
