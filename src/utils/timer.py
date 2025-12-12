import pygame

class Timer:
    def __init__(self, duration, autostart=False):
        self.duration = duration
        self.start_time = 0
        self.active = False
        if autostart:
            self.activate()

    def activate(self):
        self.active = True
        self.start_time = pygame.time.get_ticks()
    
    def start(self):
        self.activate()

    def deactivate(self):
        self.active = False
        self.start_time = 0

    def is_finished(self):
        if not self.active:
            return False
        if pygame.time.get_ticks() - self.start_time >= self.duration:
            return True
        return False
        
    def update(self, dt=None):
        pass
        
    def get_remaining(self):
        if not self.active:
            return 0
        elapsed = pygame.time.get_ticks() - self.start_time
        remaining = self.duration - elapsed
        return max(0, remaining)
