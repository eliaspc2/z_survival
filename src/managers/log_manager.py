import pygame

class LogManager:
    """
    Handles internal logging and user-facing notifications.

    Responsibility:
        - Stores a list of recent messages (Combat Log).
        - Handles message expiration/fading.
        - Provides formatted output for spawning/events.
    """
    def __init__(self):
        self.messages = [] # In-game HUD messages

    def add(self, text):
        """
        Add a message to the in-game display log.
        """
        # In-game HUD log
        self.messages.append([text, pygame.time.get_ticks()])
        if len(self.messages) > 4:
            self.messages.pop(0)

    def log_spawn(self, entity_name, sprite_path):
        """
        Print a spawn event to the system console.
        """
        # Console echo only
        msg = f"[SPAWN] Deployed: {entity_name} | Sprite: {sprite_path}"
        print(msg) 

    def clear(self):
        """
        Clear all active messages from the HUD.
        """
        self.messages = []
        
    def get_messages(self):
        """
        Retrieve the list of current messages.
        """
        return self.messages
