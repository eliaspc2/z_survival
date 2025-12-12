import pygame
import os
from src.utils.paths import get_asset_path

class AssetManager:
    """
    Centralized manager for loading and retrieving game assets (images, sounds).
    Implements caching to prevent redundant disk I/O.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AssetManager, cls).__new__(cls)
            cls._instance.images = {}
            cls._instance.sounds = {}
            cls._instance.music_vol = 0.5
            cls._instance.sfx_vol = 0.5
        return cls._instance

    def get_image(self, filename: str) -> pygame.Surface:
        """
        Retrieves an image from the cache or loads it from disk.
        Assumes images are in the 'img' directory.
        """
        from src.settings.debug import ALLOW_DEBUG, DEBUG_ASSET_LOADING
        
        if filename not in self.images:
            path = get_asset_path("img", filename)
            should_log = ALLOW_DEBUG and DEBUG_ASSET_LOADING
            
            if should_log:
                print(f"[DEBUG] AssetManager attempting to load: {filename} from {path}")
                
            try:
                img = pygame.image.load(path).convert_alpha()
                self.images[filename] = img
                if should_log:
                    print(f"[DEBUG] Successfully loaded: {filename}")
            except Exception as e:
                print(f"[AssetManager] CRITICAL ERROR: Could not load image '{filename}'.")
                print(f"               Attempted Path: {path}")
                print(f"               Reason: {e}")
                # Return a placeholder (magenta square) to make missing assets obvious
                surf = pygame.Surface((32, 32))
                surf.fill((255, 0, 255))
                self.images[filename] = surf
        
        return self.images[filename]

    def get_sound(self, filename: str) -> pygame.mixer.Sound:
        """
        Retrieves a sound from the cache or loads it from disk.
        Assumes sounds are in the 'snd' directory.
        """
        if filename not in self.sounds:
            path = get_asset_path("snd", filename)
            try:
                snd = pygame.mixer.Sound(path)
                snd.set_volume(self.sfx_vol)
                self.sounds[filename] = snd
            except Exception as e:
                print(f"[AssetManager] Error loading sound {filename}: {e}")
                self.sounds[filename] = None # Cache failure to avoid repeated retries
        
        return self.sounds.get(filename)

    def play_sound(self, filename: str):
        """Helper to play a sound directly if it exists."""
        snd = self.get_sound(filename)
        if snd:
            snd.play()

    def set_sfx_volume(self, volume: float):
        self.sfx_vol = max(0.0, min(1.0, volume))
        for snd in self.sounds.values():
            if snd:
                snd.set_volume(self.sfx_vol)

    def set_music_volume(self, volume: float):
        self.music_vol = max(0.0, min(1.0, volume))
        try:
            pygame.mixer.music.set_volume(self.music_vol)
        except Exception:
            pass
