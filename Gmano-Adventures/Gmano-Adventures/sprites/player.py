import pygame
import os
import logging
from settings import *
from pygame.math import Vector2 as vec

class Player(pygame.sprite.Sprite):
    def __init__(self, ground_y, x):
        super().__init__()
        
        # Configurações
        self.direction = "R"
        self.current_frame = 0
        self.last_anim_update = 0
        self.anim_speed = 100
        
        # --- CARREGAMENTO DE SPRITES ---
        self._load_sprites()
        
        # Imagem inicial
        self.image = self.idle_r
        self.rect = self.image.get_rect()
        
        # Física
        self.pos = vec(x, ground_y)
        self.vel = vec(0, 0)
        self.acc = vec(0, 0)
        self.ground_level = ground_y
        self.on_ground = True
        
        # Status
        self.score = 0
        self.current_health = PLAYER_MAX_HEALTH
        self.is_alive = True
        self.rect.midbottom = (round(self.pos.x), round(self.pos.y))

    def _load_sprites(self):
        """ 
        Carrega sprites usando o diretório de trabalho atual (onde está o main.py).
        Isso evita erros de caminho relativo dentro da pasta sprites.
        """
        
        # Pega a pasta onde o comando python foi executado (Raiz do projeto)
        work_dir = os.getcwd()
        img_dir = os.path.join("Gmano-Adventures", "img", "player")

        print(f"\n--- DEBUG PLAYER ---")
        print(f"Procurando imagens em: {img_dir}")

        def load_img(name):
            full_path = os.path.join(img_dir, name)
            try:
                img = pygame.image.load(full_path).convert_alpha()
                # Se a imagem carregar, avisa no terminal
                print(f"[SUCESSO] Carregou: {name}")
                return img
            except (FileNotFoundError, pygame.error) as e:
                # Se falhar, avisa no terminal ONDE ele tentou procurar
                print(f"[ERRO] Falha ao carregar: {name}")
                print(f"       Tentou abrir: {full_path}")
                
                # Cria o quadrado verde de emergência
                surf = pygame.Surface((40, 40))
                surf.fill((0, 255, 0)) 
                return surf

        # Carrega Idle (Parado)
        self.idle_r = load_img("player_waitr.png")
        self.idle_l = pygame.transform.flip(self.idle_r, True, False)
        
        # Carrega Correndo
        self.run_r = []
        for i in range(1, 5):
            # Tenta carregar running1, 2, 3, 4
            # Se não tiver os arquivos, ele vai usar quadrados verdes, mas o jogo roda
            self.run_r.append(load_img(f"player_runningr{i}.png"))
        self.run_l = [pygame.transform.flip(img, True, False) for img in self.run_r]
        
        # Carrega Pulando
        self.jump_r = load_img("player_jumpingr1.png")
        self.jump_l = pygame.transform.flip(self.jump_r, True, False)
        
        print("--- FIM DEBUG PLAYER ---\n")

    def _animate(self):
        now = pygame.time.get_ticks()
        
        # Pulo
        if not self.on_ground:
            self.image = self.jump_r if self.direction == "R" else self.jump_l
            return

        # Correndo
        if abs(self.vel.x) > 0.5: 
            if now - self.last_anim_update > self.anim_speed:
                self.last_anim_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_r)
                self.image = self.run_r[self.current_frame] if self.direction == "R" else self.run_l[self.current_frame]
        # Parado
        else:
            self.image = self.idle_r if self.direction == "R" else self.idle_l

        # Alinha o rect
        old_bottom = self.rect.bottom
        old_centerx = self.rect.centerx
        self.rect = self.image.get_rect()
        self.rect.bottom = old_bottom
        self.rect.centerx = old_centerx

    def update(self):
        if not self.is_alive: return
        
        # Física
        keys = pygame.key.get_pressed()
        self.acc = vec(0, PLAYER_GRAVITY)
        
        # Teclas WASD ou Setas
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.acc.x = -PLAYER_ACC
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.acc.x = PLAYER_ACC
        
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.vel += self.acc

        # Limitador de Velocidade
        if abs(self.vel.x) > PLAYER_MAX_SPEED:
            self.vel.x = PLAYER_MAX_SPEED if self.vel.x > 0 else -PLAYER_MAX_SPEED
        if abs(self.vel.x) < 0.1: self.vel.x = 0
        
        self.pos += self.vel + 0.5 * self.acc
        
        if self.pos.x > LEVEL_WIDTH_LONG: self.pos.x = LEVEL_WIDTH_LONG
        if self.pos.x < 0: self.pos.x = 0
        
        if self.pos.y > self.ground_level:
            self.pos.y = self.ground_level
            self.vel.y = 0
            self.on_ground = True
            
        self.rect.midbottom = (round(self.pos.x), round(self.pos.y))
        self._animate()

    def jump(self):
        if self.on_ground:
            self.vel.y = PLAYER_JUMP_STRENGTH
            self.on_ground = False

    def jump_cut(self):
        if self.vel.y < PLAYER_JUMP_CUTOFF: self.vel.y = PLAYER_JUMP_CUTOFF

    def take_damage(self, amount):
        self.current_health -= amount
        if self.current_health <= 0: self.is_alive = False
        
    def add_score(self, points):
        self.score += points