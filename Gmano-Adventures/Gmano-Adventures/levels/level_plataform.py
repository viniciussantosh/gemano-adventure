import pygame
import os
from settings import *

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, texture_name, fallback_color):
        super().__init__()
        self.image = None
        self.rect = pygame.Rect(x, y, width, height)
        
        # Tenta carregar imagem
        try:
            # Caminho absoluto para evitar erros
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            img_path = os.path.join(base_dir, "img", texture_name)
            loaded = pygame.image.load(img_path).convert()
            self.image = pygame.transform.scale(loaded, (width, height))
        except:
            pass # Se falhar, self.image continua None

        # Fallback: Retângulo Colorido
        if self.image is None:
            self.image = pygame.Surface((width, height))
            self.image.fill(fallback_color)
            pygame.draw.rect(self.image, WHITE, (0,0,width,height), 2) # Borda

class Cenario:
    def __init__(self, map_type):
        self.platforms = pygame.sprite.Group()
        self.background_image = None
        self.map_type = map_type # "CAXIAS", "GOTARDO" ou "ARENA"
        
        # Define largura do mapa
        if self.map_type == "ARENA":
            self.level_w = LEVEL_WIDTH_BOSS
        else:
            self.level_w = LEVEL_WIDTH_LONG

        # Tenta carregar Background
        bg_name = "bg_caxias.png" if map_type == "CAXIAS" else "bg_floresta.png"
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            path = os.path.join(base_dir, "img", bg_name)
            img = pygame.image.load(path).convert()
            self.background_image = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background_image = None # Ficará preto no draw do main

        self.create_level()

    def create_level(self):
        tile_width = 1280
        
        # Configura textura do chão
        if self.map_type == "CAXIAS":
            texture = "calcada.png"
            color = (100, 100, 100) # Cinza
        else:
            texture = "terra.png"
            color = (101, 67, 33) # Marrom Terra

        # Cria o chão
        for x in range(0, self.level_w + tile_width, tile_width):
            w = min(tile_width, self.level_w - x)
            if w <= 0: break
            
            plat = Platform(x, SCREEN_HEIGHT - GROUND_HEIGHT, w, GROUND_HEIGHT, texture, color)
            self.platforms.add(plat)

        # Se for ARENA, cria paredes invisíveis nas bordas
        if self.map_type == "ARENA":
            wall_l = Platform(-50, 0, 50, SCREEN_HEIGHT, "", BLACK)
            wall_r = Platform(SCREEN_WIDTH, 0, 50, SCREEN_HEIGHT, "", BLACK)
            self.platforms.add(wall_l, wall_r)

        self.ground_top_y = SCREEN_HEIGHT - GROUND_HEIGHT

    def get_ground_top_y(self):
        return self.ground_top_y