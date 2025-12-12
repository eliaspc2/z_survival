import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
from src.entities.base.fusible_enemy import FusibleEnemy
from src.utils.debug_log import log_debug
from src.settings.debug import DEBUG_COLLISION_EVENTS, DEBUG_AUTOPLAY_MODE, AUTOPLAY_BLOCK_SCORE

class CollisionManager:
    """
    Manages all collision detection and resolution logic.
    
    Responsibility:
        - Detects overlaps between Player/Projectiles and Enemies.
        - Applies damage, knockback, and handles entity death.
        - Resolves "Fusion" mechanic mechanics between zombies.
        - Manages Bullet vs Spit interception.
        
    Behavior:
        - Uses Pygame sprite groups for efficient collision checks.
        - Triggers visual particles and audio (if any) on impact.
    """
    def __init__(self, game):
        self.game = game

    def check_powerups(self):
        """
        Detects collision between Player and PowerUps.
        
        Applies the powerup effect if a collision occurs and removes the item.
        """
        hits = pygame.sprite.spritecollide(self.game.player, self.game.powerups, True)
        if hits:
             for hit in hits:
                 if hit.apply_effect(self.game.player):
                     self.game.logger.add(f"POWERUP: {hit.p_type.upper()} ACTIVATED!")
                     if not (DEBUG_AUTOPLAY_MODE and AUTOPLAY_BLOCK_SCORE):
                        self.game.data_manager.update_stats(powerups=1)
                     # Sound is handled by individual powerup classes
                     log_debug(DEBUG_COLLISION_EVENTS, "POWERUP", f"pickup '{hit.p_type}' by Player")

    def check_collisions(self):
        """
        Run all collision checks for a single game frame.
        """
        self.check_bullet_zombie()
        self.check_zombie_player()
        self.check_spit_player()
        self.check_bullet_spit()
        self.check_zombie_fusion()
        self.check_powerups()

    def check_bullet_zombie(self):
        """
        Bullet vs Zombie logic.
        
        - Applies damage to zombie.
        - Spawns blood particles.
        - Handles zombie death (Score increase, Logging).
        - Removes bullet on impact.
        """
        hits = pygame.sprite.groupcollide(self.game.zombies, self.game.bullets, False, True)
        for zombie, bullets in hits.items():
            for bullet in bullets:
                zombie.health -= bullet.damage
                log_debug(DEBUG_COLLISION_EVENTS, "COLLISION", f"Bullet hit {type(zombie).__name__}(id={id(zombie)})")
                self.game.debug.log_instantiation(zombie, f"HIT by Bullet. HP: {zombie.health}")
                self.game.particles.create_blood_splatter(zombie.rect.centerx, zombie.rect.centery, GREEN) # Green blood
                self.game.sounds.play('hit')
                
                # Visual Feedback: Centralized
                zombie.trigger_visual_feedback(amount=bullet.damage, color=POPUP_COLOR_ENEMY, shake=SHAKE_INTENSITY_HIT)
                
            if zombie.health <= 0:
                zombie.kill()
                self.game.debug.log_instantiation(zombie, "DESTROYED (Killed)")
                
                # Block Score in AutoPlay
                if not (DEBUG_AUTOPLAY_MODE and AUTOPLAY_BLOCK_SCORE):
                    self.game.score += zombie.score_value
                    self.game.data_manager.update_stats(kills=1)
                else:
                    log_debug(DEBUG_COLLISION_EVENTS, "SCORE", "Score update blocked by AutoPlay")

                self.game.sounds.play('zombie_die')
                # self.game.add_log(LOG_KILL.format(zombie.score_value)) # Removed individual kill log to reduce spam, or keep?
                # User didn't ask to remove, but standard practice. Let's keep it but formatted.
                self.game.logger.add(loc("LOG_KILL").format(zombie.score_value))
                self.game.particles.create_blood_splatter(zombie.rect.centerx, zombie.rect.centery, GREEN)
                
                # Visual Feedback: Shake on Death
                if hasattr(self.game, 'camera'):
                     self.game.camera.shake(SHAKE_INTENSITY_HIT)

    def check_zombie_player(self):
        """
        Zombie vs Player (Melee) logic.
        
        - If Shield is active, kills zombie instantly without player damage.
        - Otherwise, applies damage to Player and knockback.
        - Checks for Game Over condition.
        """
        # Changed to True (Kill Zombie on Impact)
        hits = pygame.sprite.spritecollide(self.game.player, self.game.zombies, True)
        if hits:
            if self.game.player.shield_active:
                 # Shield Kills Zombies safely
                 for hit in hits:
                     self.game.data_manager.update_stats(kills=1)
                     self.game.particles.create_blood_splatter(hit.rect.centerx, hit.rect.centery, (50, 50, 255))
                 return

            now = pygame.time.get_ticks()
            for hit in hits:
                # Apply Damage via Player method
                damage_taken = hit.damage # Simplified, actual damage logic is inside take_damage usually
                # But player.take_damage returns bool (survived? or hurt?).
                # Let's trust player.take_damage handles internal health.
                # Wait, take_damage returns True if damaged.
                
                if self.game.player.take_damage(hit.damage):
                    # Knockback (Only if damaged)
                    vec = self.game.player.pos - hit.pos
                    if vec.length_squared() > 0:
                        vec = vec.normalize()
                    self.game.player.pos += vec * PLAYER_KNOCKBACK
                    self.game.player.rect.center = self.game.player.pos
                    
                    # Visual Feedback: Centralized
                    self.game.player.trigger_visual_feedback(amount=hit.damage, color=POPUP_COLOR_PLAYER, shake=SHAKE_INTENSITY_HIT)
                
                log_debug(DEBUG_COLLISION_EVENTS, "COLLISION", f"{type(hit).__name__}(id={id(hit)}) hit Player")
                
                # Visuals (Always show blood/log on zombie death?)
                self.game.debug.log_instantiation(hit, "DESTROYED (Suicide on Player)")
                self.game.particles.create_blood_splatter(hit.rect.centerx, hit.rect.centery, GREEN) # Zombie blood
                
                log_debug(DEBUG_COLLISION_EVENTS, "COLLISION", f"Player HIT by {type(hit).__name__} | Damage: {hit.damage} | HP: {self.game.player.health}")

    def check_spit_player(self):
        """
        Projectile (Acid/Rock) vs Player logic.
        """
        # Shield Check
        if self.game.player.shield_active:
            pygame.sprite.spritecollide(self.game.player, self.game.spits, True, pygame.sprite.collide_circle)
            return

        hits = pygame.sprite.spritecollide(self.game.player, self.game.spits, True, pygame.sprite.collide_circle)
        if hits:
            for hit in hits:
                self.game.particles.create_blood_splatter(self.game.player.rect.centerx, self.game.player.rect.centery, GREEN) # Acid
                self.game.player.take_damage(hit.damage)

    def check_zombie_fusion(self):
        """
        Fusion Mechanic Logic.
        
        Checks if two zombies overlap. If they do:
        - The larger zombie 'consumes' the smaller one.
        - Scales up, heals, and increases damage.
        - The other zombie is destroyed.
        """
        # Fusion Mechanic (Experimental)
        # Fusion Mechanic
        # Optimize: Use groupcollide to find any overlaps instantly
        hits = pygame.sprite.groupcollide(self.game.zombies, self.game.zombies, False, False)
        
        for zombie, contacts in hits.items():
            # Validation
            if not isinstance(zombie, FusibleEnemy) or not zombie.alive():
                continue
            
            if zombie.last_fusion + FUSION_COOLDOWN > pygame.time.get_ticks():
                continue

            for other in contacts:
                if other == zombie or not other.alive():
                    continue
                    
                if not isinstance(other, FusibleEnemy):
                    continue
                    
                # Both valid, Fuse check
                if other.last_fusion + FUSION_COOLDOWN <= pygame.time.get_ticks():
                    if zombie.scale >= other.scale:
                        zombie.grow(other.health)
                        self.game.debug.log_instantiation(zombie, f"FUSION with {type(other).__name__}")
                        other.kill()
                        self.game.logger.add(loc("LOG_FUSION"))
                        break 
                        # Break inner loop since zombie has fused? 
                        # Yes, avoids fusing multiple times in one frame against different targets unnecessarily. 

    def check_bullet_spit(self):
        """
        Bullet vs Projectile interception.
        
        Allows players to shoot down incoming acid or rocks.
        """
        # Bullets destroy acid spits
        hits = pygame.sprite.groupcollide(self.game.spits, self.game.bullets, True, True)
        if hits:
            count = len(hits)
            self.game.score += count * ACID_SPIT_SCORE 
            for spit, bullets in hits.items():
                 self.game.debug.log_instantiation(spit, "DESTROYED (Shot by Player)")
                 for b in bullets:
                      self.game.debug.log_instantiation(b, "DESTROYED (Hit Spit)") 
