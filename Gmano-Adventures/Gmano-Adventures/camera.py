# camera.py
import pygame
from settings import *

class Camera:
    def __init__(self, width, height):
        # Cria um retângulo que representa a visão da câmera
        self.camera_rect = pygame.Rect(0, 0, width, height)
        self.world_width = width
        self.world_height = height

    def apply(self, entity):
        """ 
        Recebe um Sprite e retorna a posição dele AJUSTADA pela câmera.
        É isso que faz os objetos se moverem na tela.
        """
        return entity.rect.move(self.camera_rect.topleft)

    # camera.py

    def update(self, target):
        # 1. Foca no centro do alvo (Player)
        x = -target.rect.centerx + int(SCREEN_WIDTH / 2)
        y = 0 

        # 2. Limite Esquerdo (Início do Mapa)
        x = min(0, x) 
        
        # 3. Limite Direito (Fim do Mapa)
        # ESTA LINHA É A IMPORTANTE:
        # Ela usa self.world_width (ex: 4000) para calcular o fim.
        min_x = -(self.world_width - SCREEN_WIDTH)
        x = max(min_x, x)

        self.camera_rect = pygame.Rect(x, y, self.world_width, self.world_height)