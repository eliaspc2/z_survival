from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.managers.asset_manager import AssetManager
from src.utils.debug_log import log_debug
from src.settings.debug import DEBUG_AUDIO_EVENTS, ENABLE_AUDIO

class SoundManager:
    """
    Manages playback of sound effects and music.
    Delegates loading to AssetManager.
    """
    def __init__(self):
        # No game dependency needed
        self.assets = AssetManager()
        self.sounds_map = {}
        
        if not ENABLE_AUDIO:
            return

        self._init_sound_map()
        
    def _init_sound_map(self):
        """Map logical names to filenames."""
        # Mapping constants to keys
        self.sounds_map = {
            'shoot': SND_SHOOT,
            'hit': SND_HIT,
            'zombie_die': SND_ZOMBIE_DIE,
            'player_hurt': SND_PLAYER_HURT,
            'boss_roar': SND_BOSS_ROAR,
            'levelup': SND_LEVEL_UP,
            'gameover': SND_GAME_OVER,
            'powerup': 'powerup.wav',
            'rapidfire': 'rapidfire.wav',
            'dash': SND_DASH,
            'pulse': SND_PULSE
        }
        # Preload sounds creates the cache entry in AssetManager
        for name, filename in self.sounds_map.items():
            self.assets.get_sound(filename)

    def play(self, name: str):
        """
        Play a sound by logical name (e.g. 'shoot').
        """
        if not ENABLE_AUDIO: return

        filename = self.sounds_map.get(name)
        if filename:
            snd = self.assets.get_sound(filename)
            if snd:
                snd.play()
                log_debug(DEBUG_AUDIO_EVENTS, "AUDIO", f"play '{name}'")
            else:
                log_debug(DEBUG_AUDIO_EVENTS, "AUDIO", f"failed '{name}' reason=load_error")
        else:
            log_debug(DEBUG_AUDIO_EVENTS, "AUDIO", f"failed '{name}' reason=not_found")

    def play_music(self):
        """Play background music loop."""
        if not ENABLE_AUDIO: return
        # AssetManager doesn't handle music streaming yet, or does it?
        # Music is usually streamed, not loaded as Sound.
        # I'll implement music loading here using paths directly or add to AssetManager.
        # For simplicity, let's use paths here.
        from src.utils.paths import get_asset_path
        import pygame
        
        path = get_asset_path("snd", "music.wav")
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.assets.music_vol)
            pygame.mixer.music.play(-1)
        except Exception as e:
            print(f"[SoundManager] Error playing music: {e}")

    def set_music_volume(self, val: float):
        self.assets.set_music_volume(val)

    def set_sfx_volume(self, val: float):
        self.assets.set_sfx_volume(val)

    @property
    def vol_music(self):
        return self.assets.music_vol

    @property
    def vol_sfx(self):
        return self.assets.sfx_vol

    def change_vol_music(self, delta: float):
        new_vol = self.vol_music + delta
        new_vol = max(0.0, min(1.0, new_vol))
        self.set_music_volume(new_vol)

    def change_vol_sfx(self, delta: float):
        new_vol = self.vol_sfx + delta
        new_vol = max(0.0, min(1.0, new_vol))
        self.set_sfx_volume(new_vol)
