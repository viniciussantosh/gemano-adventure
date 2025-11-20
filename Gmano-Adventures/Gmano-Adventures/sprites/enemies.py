import pygame
import os
import random
from settings import *
from pygame.math import Vector2 as vec

class GenericEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color, speed, player_ref, img_name):
        super().__init__()
        self.player = player_ref
        self.rect = pygame.Rect(x, y, width, height)
        self.pos = vec(x, y)
        self.vel = vec(0, 0)
        self.acc = vec(0, 0)
        self.speed = speed
        self.direction = random.choice([-1, 1])
        self.ground_level = SCREEN_HEIGHT - GROUND_HEIGHT
        self.sight_range = 400 
        self.is_chasing = False

        # --- CARREGAMENTO DE IMAGEM ROBUSTO ---
        self.image = None
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            path = os.path.join(base_dir, "img", "enemies", img_name)
            loaded = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(loaded, (width, height))
        except:
            pass # Falha silenciosa
            
        if self.image is None:
            self.image = pygame.Surface((width, height))
            self.image.fill(color)

        self.rect = self.image.get_rect()
        self.rect.midbottom = self.pos

    def update(self):
        # Despawn (Otimização)
        if abs(self.player.pos.x - self.pos.x) > 1500:
            self.kill()
            return

        dist = self.player.pos.x - self.pos.x
        self.ai_behavior(dist)

        self.acc = vec(0, PLAYER_GRAVITY)
        self.vel.x = self.speed * self.direction
        self.vel.y += self.acc.y
        self.pos += self.vel + 0.5 * self.acc

        if self.pos.y > self.ground_level:
            self.pos.y = self.ground_level
            self.vel.y = 0

        if not self.is_chasing:
            # Patrulha: bate e volta nos limites do mundo
            if self.pos.x > LEVEL_WIDTH_LONG: self.direction = -1
            elif self.pos.x < 0: self.direction = 1
        
        self.rect.midbottom = self.pos
    
    def ai_behavior(self, distance): pass
    def take_damage(self, amount): self.kill()
    def draw_shadow(self, surface, camera): pass

# --- CLASSES ESPECÍFICAS ---

class Inimigo1(GenericEnemy):
    def __init__(self, x, y, player_ref, fase=2):
        # Fase 2: Menina (Rosa) | Fase 3: Banana (Amarela)
        color = COLOR_F2_I1 if fase == 2 else COLOR_F3_I1
        name = "menina.png" if fase == 2 else "banana.png"
        
        super().__init__(x, y, 40, 50, color, speed=2, player_ref=player_ref, img_name=name)
        self.fase = fase
        
        if fase == 3: # Config Banana
            self.speed = 0
            self.pos = vec(x, -100)
            self.state = "WARNING"
            self.warning_timer = pygame.time.get_ticks()
            self.target_x = x
            self.target_ground = y

    def ai_behavior(self, dist):
        if self.fase == 2: # Menina persegue
            if abs(dist) < self.sight_range:
                self.is_chasing = True
                self.direction = 1 if dist > 0 else -1
            else: self.is_chasing = False

    def update(self):
        if self.fase == 2: super().update()
        elif self.fase == 3: # Banana cai
            now = pygame.time.get_ticks()
            if self.state == "WARNING":
                if now - self.warning_timer > 2000:
                    self.state = "FALLING"
                    self.pos = vec(self.target_x, -50)
            elif self.state == "FALLING":
                self.acc = vec(0, PLAYER_GRAVITY)
                self.vel += self.acc
                self.pos += self.vel + 0.5 * self.acc
                if self.pos.y >= self.target_ground: self.kill()
                self.rect.midbottom = self.pos

    def draw_shadow(self, surface, camera):
        if self.fase == 3 and self.state == "WARNING":
            rect = pygame.Rect(0,0,40,10)
            rect.centerx = self.target_x
            rect.bottom = self.target_ground
            rect = rect.move(camera.camera_rect.topleft)
            s = pygame.Surface((40,10), pygame.SRCALPHA)
            pygame.draw.ellipse(s, COLOR_SHADOW, (0,0,40,10))
            surface.blit(s, rect)

class Inimigo2(GenericEnemy):
    def __init__(self, x, y, player_ref, fase=2):
        color = COLOR_F2_I2 if fase == 2 else COLOR_F3_I2
        name = "bandido.png" if fase == 2 else "cobra.png"
        speed = 4 if fase == 2 else 5
        h = 50 if fase == 2 else 25 # Cobra é baixinha
        super().__init__(x, y, 40, h, color, speed, player_ref, name)
        self.sight_range = 600

    def ai_behavior(self, dist):
        if abs(dist) < self.sight_range:
            self.is_chasing = True
            self.direction = 1 if dist > 0 else -1
        else: self.is_chasing = False

class Inimigo3(GenericEnemy):
    def __init__(self, x, y, player_ref, fase=2):
        color = COLOR_F2_I3 if fase == 2 else COLOR_F3_I3
        name = "carro.png" if fase == 2 else "pitbull.png"
        speed = 7 if fase == 2 else 4
        w = 100 if fase == 2 else 60
        super().__init__(x, y, w, 50, color, speed, player_ref, name)