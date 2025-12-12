import pygame
import random
from src.entities.zombies.standard.zombie import StandardZombie
from src.entities.zombies.fast.zombie import FastZombie
from src.entities.zombies.tank.zombie import TankZombie
from src.entities.zombies.ranged.zombie import RangedZombie
from src.entities.bosses.goliath.goliath import Goliath
from src.entities.bosses.hive.hive import Hive
from src.entities.bosses.hive.bee import Bee
from src.entities.powerups.medkit import Medkit
from src.entities.powerups.ammo import Ammo
from src.entities.powerups.shield import Shield

class GameSerializer:
    """
    Handles serialization and deserialization of the active game session.
    Separates data structure knowledge from game logic.
    """
    
    @staticmethod
    def capture_session(game):
        """
        Capture the current game state into a dictionary.
        """
        player = game.player
        
        # Entities
        zombies_data = []
        for z in game.zombies:
            z_type = getattr(z, 'z_type', 'standard')
            if isinstance(z, Goliath): z_type = 'goliath'
            elif isinstance(z, Hive): z_type = 'hive'
            elif isinstance(z, Bee): z_type = 'bee'
            
            zombies_data.append({
                "type": z_type,
                "x": z.pos.x,
                "y": z.pos.y,
                "hp": z.health
            })
            
        powerups_data = []
        for p in game.powerups:
            p_type = "medkit"
            if isinstance(p, Medkit): p_type = "medkit"
            elif isinstance(p, Ammo): p_type = "ammo"
            elif isinstance(p, Shield): p_type = "shield"
            
            powerups_data.append({
                "type": p_type,
                "x": p.rect.centerx,
                "y": p.rect.centery
            })

        # Projectiles
        projectiles_data = []
        for b in game.bullets:
            if hasattr(b, 'to_dict'):
               projectiles_data.append(b.to_dict())

        state = {
            "version": 1,
            "level": game.level,
            "score": game.score,
            "difficulty": game.last_difficulty,
            "spawn_rate": game.spawn_rate,
            "rng_state": random.getstate(),
            "player": {
                "x": player.pos.x,
                "y": player.pos.y,
                "hp": player.health,
                "vel_x": player.vel.x,
                "vel_y": player.vel.y,
                "shield_data": (player.shield_active, player.shield_end_time - pygame.time.get_ticks()),
                "rapid_data": (player.rapid_fire_active, player.rapid_fire_end_time - pygame.time.get_ticks()),
                "cooldowns": {
                    "dash": player.last_dash,
                    "pulse": player.last_pulse
                }
            },
            "zombies": zombies_data,
            "powerups": powerups_data,
            "projectiles": projectiles_data
        }
        return state

    @staticmethod
    def restore_session(game, state):
        """
        Reconstruct the game state from saved dictionary.
        """
        if not state: return
        
        # 1. Globals
        game.level = state.get("level", 1)
        game.score = state.get("score", 0)
        # Apply difficulty directly to game logic if needed, or assume game.logic calls this
        # But serializer shouldn't depend on game.logic
        # We can call game.apply_difficulty if it exists in controller, which it does.
        game.apply_difficulty(state.get("difficulty", 2))
        game.spawn_rate = state.get("spawn_rate", 1500)
        
        if "rng_state" in state:
            try:
                rng = state["rng_state"]
                rng_tuple = (rng[0], tuple(rng[1]), rng[2])
                random.setstate(rng_tuple)
            except Exception:
                print("[Serializer] Failed to restore RNG state.")

        # 2. Player
        p_data = state["player"]
        game.player.pos = pygame.math.Vector2(p_data["x"], p_data["y"])
        game.player.health = p_data["hp"]
        game.player.vel = pygame.math.Vector2(p_data.get("vel_x", 0), p_data.get("vel_y", 0))
        
        # Restore Buffs
        shield_active, shield_rem = p_data.get("shield_data", (False, 0))
        if shield_active:
            game.player.activate_shield(shield_rem)
            
        rapid_active, rapid_rem = p_data.get("rapid_data", (False, 0))
        if rapid_active:
            game.player.activate_rapid_fire(rapid_rem)

        # 3. Entities
        game.zombies.empty()
        game.bullets.empty()
        game.powerups.empty()
        game.explosions.empty()
        
        # Cleanup sprites (keep player)
        for s in game.all_sprites:
            if s != game.player:
                s.kill()

        # Rebuild Zombies
        type_map = {
            'standard': StandardZombie,
            'fast': FastZombie,
            'tank': TankZombie,
            'ranged': RangedZombie,
            'goliath': Goliath,
            'hive': Hive,
            'bee': Bee
        }
        
        for z_data in state["zombies"]:
            z_type = z_data["type"]
            cls = type_map.get(z_type, StandardZombie)
            z = cls(game, z_data["x"], z_data["y"])
            z.health = z_data["hp"]
            game.zombies.add(z)
            game.all_sprites.add(z)
            
        # Rebuild Powerups
        pu_map = {'medkit': Medkit, 'ammo': Ammo, 'shield': Shield}
        for p_data in state["powerups"]:
            cls = pu_map.get(p_data["type"], Medkit)
            p = cls(game, p_data["x"], p_data["y"])
            game.powerups.add(p)
            game.all_sprites.add(p)
            
        # Rebuild Projectiles (New)
        if "projectiles" in state:
             from src.entities.base.projectile import Projectile
             for proj_data in state["projectiles"]:
                 Projectile.from_dict(game, proj_data)
