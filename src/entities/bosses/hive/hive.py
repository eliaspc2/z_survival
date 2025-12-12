import pygame
import random
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.boss import Boss
from src.entities.bosses.hive.bee import Bee

class Hive(Boss):
    """
    Boss 2: A stationary(ish) spawner unit.
    
    Abilities:
        - Swarm: Spawns waves of 'Bee' minions.
    
    Behavior:
        - Tries to maintain distance (Keep-Away).
        - Relies on minions for damage.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y, boss_type='hive')
        
        # Stats overrides
        self.max_health = BOSS_HIVE_HEALTH
        self.health = self.max_health
        self.speed = BOSS_HIVE_SPEED
        self.damage = BOSS_HIVE_DAMAGE
        self.score_value = BOSS_HIVE_SCORE
        self.color = BOSS_HIVE_COLOR
        self.scale = 3.0
        self.attack_range = BOSS_HIVE_ATTACK_RANGE
        self.glow_radius = BOSS_HIVE_GLOW_RADIUS
        
        # Load Image
        self.load_image(BOSS_HIVE_IMG)
        
    def update(self, player_pos, dt):
        dist = self.pos.distance_to(player_pos)
        self.update_behavior(player_pos, dt, dist)
        super().update_movement(dt)
        # Hive doesn't necessarily rotate to face player, but let's keep it consistant or override if needed.
        # Boss base class has update_rotation. Hive might look better statically valid or facing player.
        # Let's keep facing player.
        super().update_rotation(player_pos)

    def update_behavior(self, player_pos, dt, dist):
        # Hive Logic: Keep distance -> Spawn Minions -> Repeat
        now = pygame.time.get_ticks()
        
        # Movement: Force Entry or Keep Distance
        if self.pos.y < BOSS_HIVE_ENTRY_Y:
             # Force enter arena
             self.vel = pygame.math.Vector2(0, 1) * self.speed
        else:
            # Try to stay away
            direction = player_pos - self.pos
            if dist < BOSS_HIVE_KEEPAWAY_DIST:
                speed_mult = -0.5
            else:
                speed_mult = 0.5
                
            if direction.magnitude() > 0:
                direction = direction.normalize()
            self.vel = direction * self.speed * speed_mult
        
        # Attack: Spawn Bees Only (No projectiles)
        if now - self.last_special > BOSS_HIVE_SPAWN_CD: 
            self.last_special = now
            
            # Spawn Swarm
            self.game.logger.add("THE HIVE RELEASES A SWARM!")
            for _ in range(BOSS_HIVE_SWARM_COUNT): 
                offset_x = random.randint(-BOSS_HIVE_SPAWN_OFFSET, BOSS_HIVE_SPAWN_OFFSET)
                offset_y = random.randint(-BOSS_HIVE_SPAWN_OFFSET, BOSS_HIVE_SPAWN_OFFSET)
                
                # Spawn Bee
                bee = Bee(self.game, self.rect.centerx + offset_x, self.rect.centery + offset_y)
                self.game.all_sprites.add(bee)
                self.game.zombies.add(bee)
