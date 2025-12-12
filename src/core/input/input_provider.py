from abc import ABC, abstractmethod
import pygame

class InputProvider(ABC):
    """
    Abstract interface for Input Controllers (Human vs Autoplay).
    Allows the game to be agnostic about the source of input.
    """
    
    @abstractmethod
    def process_events(self):
        """
        Process the OS event loop (Pygame events).
        Must handle QUIT events to prevent hanging.
        Should update internal state based on inputs.
        """
        pass

    @abstractmethod
    def get_movement_vector(self) -> pygame.math.Vector2:
        """
        Return the normalized movement direction vector.
        """
        pass

    @abstractmethod
    def get_aim_position(self):
        """
        Return the target aim position (x, y) if available, or None.
        If None, the entity should aim based on movement or last known angle.
        """
        pass
    
    @abstractmethod
    def get_aim_data_is_mouse(self) -> bool:
        """
        Return True if aim is mouse-based (affects cursor usage), False if keyboard/gamepad.
        """
        pass

    @abstractmethod
    def should_fire(self) -> bool:
        """
        Return True if the fire action is triggered.
        """
        pass
        
    @abstractmethod
    def should_dash(self) -> bool:
        """
        Return True if dash ability is triggered.
        """
        pass

    @abstractmethod
    def should_pulse(self) -> bool:
        """
        Return True if pulse ability is triggered.
        """
        pass

    @abstractmethod
    def is_pause_requested(self) -> bool:
        """
        Return True if pause is requested.
        """
        pass
    
    @abstractmethod
    def get_menu_action(self, options=None, selected_index=0):
        """
        Return a menu action: 'UP', 'DOWN', 'SELECT', 'BACK', 'NONE'.
        """
        pass
        
    @abstractmethod
    def get_rotation_direction(self) -> float:
        """
        Return rotation direction float (-1.0 to 1.0) for keyboard turning.
        """
        pass
