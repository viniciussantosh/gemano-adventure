import pygame
import os
from sprites.enemies import GenericEnemy
from settings import *

class Boss(GenericEnemy):
    def __init__(self, x, y, player_ref):
        # Pitbull Gigante! (150x100)
        super().__init__(x, y, 150, 100, COLOR_BOSS, speed=2, player_ref=player_ref, img_name="boss_pitbull.png")
        self.max_health = 15
        self.current_health = 15
        self.sight_range = 5000 # Vê a arena toda

    def ai_behavior(self, dist):
        # Persegue sempre
        self.direction = 1 if dist > 0 else -1

    def take_damage(self, amount):
        self.current_health -= amount
        self.speed += 0.5 # Fica mais rápido a cada hit
        if self.current_health <= 0:
            self.kill()

    def draw_health(self, surface, camera):
        if self.current_health > 0:
            pos = camera.apply(self)
            # Barra de vida acima da cabeça
            pygame.draw.rect(surface, BLACK, (pos.x, pos.y-25, 150, 15))
            
            fill_pct = self.current_health / self.max_health
            pygame.draw.rect(surface, RED, (pos.x, pos.y-25, 150 * fill_pct, 15))
            pygame.draw.rect(surface, WHITE, (pos.x, pos.y-25, 150, 15), 2)