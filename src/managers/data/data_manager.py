import json
import os
import time
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.settings.debug import DEBUG_AUTOPLAY_MODE

class DataManager:
    """
    Manages persistent game data (Save/Load).
    Handles migration from legacy formats and ensures data integrity.
    """
    def __init__(self, game):
        self.game = game
        
        # Robust Path Resolution
        import sys
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.abspath(".")
            
        self.filename = os.path.join(base_dir, SAVE_FILE)
        
        self.data = self._get_default_data()
        self.load()

    def _get_default_data(self):
        """Return a fresh v3 data structure."""
        return {
            "meta": {
                "version": 3,
                "created_at": time.time(),
                "timestamp": time.time()
            },
            # Global aggregates
            "global_stats": {
                "total_kills": 0,
                "total_deaths": 0,
                "playtime_seconds": 0.0,
                "runs_started": 0,
                "max_wave_ever": 0,
                "powerups_collected": 0
            },
            "leaderboard": [], # [{"player": str, "score": int, "difficulty": str}]
            "players": {
                "default": {
                    "stats": {
                        "total_kills": 0,
                        "total_deaths": 0,
                        "playtime_seconds": 0.0,
                        "runs_started": 0,
                        "max_wave": 0,
                        "powerups_collected": 0
                    },
                    "highscores": {
                        "easy": 0,
                        "medium": 0,
                        "hard": 0,
                        "progressive": 0
                    }
                }
            },
            # Legacy fields (kept empty/unused or for compat? User said migrate keys)
            # We will use "players"["default"]["preferences"] if we want per-player prefs?
            # User ignored preferences in prompt, only talked about stats/highscores.
            # I will keep "preferences" global for now as per current file structure, or move it?
            # Currently "preferences" is at high level.
            "preferences": {
                "vol_music": 0.5,
                "vol_sfx": 0.5,
                "fullscreen": False,
                "last_difficulty": 2
            },
            "active_session": None
        }

    def load(self):
        """Load data from disk, handling migration if needed."""
        if not os.path.exists(self.filename):
            print("[DataManager] No save file found. Creating new.")
            self.save()
            self.current_player = "default"
            return

        try:
            with open(self.filename, 'r') as f:
                raw_data = json.load(f)
            
            # Validation / Migration
            if "meta" not in raw_data or raw_data["meta"].get("version", 0) < 3:
                print("[DataManager] Detected legacy data. Migrating...")
                self._migrate_legacy(raw_data)
            else:
                self._recursive_merge(self.data, raw_data)
        
        except Exception as e:
            print(f"[DataManager] Error loading data: {e}. Using defaults.")
            try: os.rename(self.filename, self.filename + ".corrupt")
            except Exception as e:
                print(f"Error saving data: {e}")
        
        self.current_player = "default"
            
    def _migrate_legacy(self, old_data):
        """Migrate v1/v2 to v3."""
        # 1. Initialize v3 structure
        self.data = self._get_default_data()
        
        # 2. Move Preferences
        if "preferences" in old_data:
            self.data["preferences"] = old_data["preferences"]
            
        # 3. Move Highscores/Stats to 'default' player
        p_data = self.data["players"]["default"]
        
        # Migrate Highscores
        if "highscores" in old_data:
            p_data["highscores"] = old_data.get("highscores", p_data["highscores"])
        elif "highscore" in old_data: # v1
             # ... v1 migration logic if strictly needed, but v2 covered it.
             pass

        # Migrate Stats
        if "stats" in old_data:
            old_stats = old_data["stats"]
            p_data["stats"] = old_stats
            # Also populate global_stats
            self.data["global_stats"].update(old_stats)
            self.data["global_stats"]["max_wave_ever"] = old_stats.get("max_wave", 0)

        # 4. Active Session
        self.data["active_session"] = old_data.get("active_session")
        
        self.save()

    def _recursive_merge(self, default, target):
        """
        Merge target into default. 
        - If key exists in both and is dict: Recurse.
        - If key exists in both and valid: Overwrite default.
        - If key in target but not default: Copy to default (Handle new players).
        """
        for k, v in target.items():
            if k not in default:
                default[k] = v
            else:
                if isinstance(v, dict) and isinstance(default[k], dict):
                    self._recursive_merge(default[k], v)
                else:
                    default[k] = v

    def save(self):
        if DEBUG_AUTOPLAY_MODE:
            return
            
        self.data["meta"]["timestamp"] = time.time()
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"[DataManager] Error saving data: {e}")

    # --- Multi-Player Stats API ---
    
    def get_player_stats(self):
        return self.data["players"][self.current_player]["stats"]

    def update_stats(self, kills=0, deaths=0, time_add=0, runs=0, max_wave=0, powerups=0):
        if DEBUG_AUTOPLAY_MODE:
            return
            
        # Update Player
        stats = self.data["players"][self.current_player]["stats"]
        stats["total_kills"] += kills
        stats["total_deaths"] += deaths
        stats["playtime_seconds"] += time_add
        stats["runs_started"] += runs
        stats["powerups_collected"] += powerups
        if max_wave > stats["max_wave"]:
            stats["max_wave"] = max_wave
            
        # Update Global
        g_stats = self.data["global_stats"]
        g_stats["total_kills"] += kills
        g_stats["total_deaths"] += deaths
        g_stats["playtime_seconds"] += time_add
        g_stats["runs_started"] += runs
        g_stats["powerups_collected"] += powerups
        if max_wave > g_stats["max_wave_ever"]:
            g_stats["max_wave_ever"] = max_wave
            
        self.save()

    # --- Highscores & Leaderboard ---

    def get_highscore(self, diff_idx):
        diff_map = {1: "easy", 2: "medium", 3: "hard", 4: "progressive"}
        key = diff_map.get(diff_idx, "medium")
        return self.data["players"][self.current_player]["highscores"].get(key, 0)

    def set_highscore(self, diff_idx, score):
        if DEBUG_AUTOPLAY_MODE:
            return False

        diff_map = {1: "easy", 2: "medium", 3: "hard", 4: "progressive"}
        diff_key = diff_map.get(diff_idx, "medium")
        
        player_data = self.data["players"][self.current_player]
        current_hs = player_data["highscores"].get(diff_key, 0)
        
        updated = False
        if score > current_hs:
            player_data["highscores"][diff_key] = score
            updated = True
            
        # Leaderboard Update
        self._update_leaderboard(self.current_player, score, diff_key)
        
        self.save()
        return updated

    def _update_leaderboard(self, player_name, score, difficulty):
        lb = self.data["leaderboard"]
        # Allow multiple entries per player if different difficulties? 
        # Or simple top list? User said: "inserir score, ordenar, top 10".
        # Assume one entry per run.
        lb.append({"player": player_name, "score": score, "difficulty": difficulty})
        
        # Sort desc by score
        lb.sort(key=lambda x: x["score"], reverse=True)
        
        # Trim to 10
        self.data["leaderboard"] = lb[:10]

    # --- Volume Accessors (Legacy/Global) ---
    def get_vol_music(self): return self.data["preferences"]["vol_music"]
    def get_vol_sfx(self): return self.data["preferences"]["vol_sfx"]
    def set_volume(self, m=None, s=None):
        if m is not None: self.data["preferences"]["vol_music"] = m
        if s is not None: self.data["preferences"]["vol_sfx"] = s
        self.save()

    # --- Session Management ---
    def save_session(self, session_data):
        self.data["active_session"] = session_data
        self.save()

    def load_session(self):
        return self.data.get("active_session")

    def clear_session(self):
        self.data["active_session"] = None
        self.save()

    def has_active_session(self):
        return self.data.get("active_session") is not None

