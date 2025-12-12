import pygame
import math
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.enemy import Enemy

class Boss(Enemy):
    def __init__(self, game, x, y, boss_type):
        super().__init__(game, x, y) 
        self.boss_type = boss_type
        self.last_special = 0
        self.special_cooldown = BOSS_DEFAULT_SPECIAL_CD
        
    def load_image(self, img_file):
        # AssetManager handles fallback
        self.image_orig = self.game.assets.get_image(img_file)
        target_size = int(ZOMBIE_SIZE * getattr(self, 'scale', 1.0))
        self.image_orig = pygame.transform.scale(self.image_orig, (target_size, target_size))
            
        self.image = self.image_orig
        self.rect = self.image.get_rect()
        self.rect.center = self.pos # self.pos comes from Enemy.__init__
        self.hitbox = self.rect.inflate(BOSS_HITBOX_INFLATE, BOSS_HITBOX_INFLATE)

    def update(self, player_pos, dt):
        # Abstract update, shouldn't be called directly usually
        self.update_movement(dt)

    def update_movement(self, dt):
        self.pos += self.vel * dt
        self.rect.center = self.pos
        
    def update_rotation(self, player_pos):
        rel_x, rel_y = player_pos.x - self.rect.centerx, player_pos.y - self.rect.centery
        angle = (180 / math.pi) * -math.atan2(rel_y, rel_x)
        self.image = pygame.transform.rotate(self.image_orig, int(angle))
        self.rect = self.image.get_rect(center=self.rect.center)
