import pygame
import os
from settings import *

class LevelVan:
    def __init__(self, game_instance):
        self.game = game_instance
        self.display_surface = pygame.display.get_surface()

        # --- Lógica do Sono ---
        self.sleep_amount = 0
        self.max_sleep = VAN_SLEEP_MAX
        
        # --- Lógica de Transição e História ---
        self.transitioning = False
        self.transition_start_time = 0
        self.transition_duration = 6000 # Aumentei para 6s para dar tempo de ler
        
        # Textos da História (Cada item é uma linha)
        self.story_lines = [
            "Finalmente...",
            "O balanço da van...",
            "O sono venceu.",
            "Acordarei em Caxias."
        ]

        # --- Assets Visuais ---
        try:
            img_path = os.path.join("img", "level1_van", "van_view.png")
            self.background = pygame.image.load(img_path).convert()
            self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except (FileNotFoundError, pygame.error):
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((50, 50, 50))
            pygame.draw.rect(self.background, (135, 206, 235), (100, 100, SCREEN_WIDTH-200, SCREEN_HEIGHT-300))

        self.dark_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.dark_overlay.fill(BLACK)
        self.dark_overlay.set_alpha(0)

        self.font = pygame.font.Font(None, 36)
        self.font_story = pygame.font.Font(None, 48) # Fonte maior para história

    def handle_event(self, event):
        if self.transitioning:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                self.sleep_amount += VAN_SLEEP_INCREASE
                # Se passar do máximo, crava no máximo
                if self.sleep_amount > self.max_sleep:
                    self.sleep_amount = self.max_sleep

    def update(self):
        # --- ESTADO DE TRANSIÇÃO (Tela Preta + História) ---
        if self.transitioning:
            self.dark_overlay.set_alpha(255)
            
            current_time = pygame.time.get_ticks()
            if current_time - self.transition_start_time > self.transition_duration:
                print("Fim da transição. Mudando para Fase 2.")
                self.game.change_state("FASE_2")
            return 

        # --- ESTADO NORMAL (JOGANDO) ---
        
        # 1. CORREÇÃO CRÍTICA: Verificar vitória ANTES de diminuir a barra
        if self.sleep_amount >= self.max_sleep:
            print("Gemano dormiu! Iniciando história...")
            self.transitioning = True
            self.transition_start_time = pygame.time.get_ticks()
            return # Sai da função imediatamente

        # 2. Diminui o sono naturalmente (Decay)
        self.sleep_amount -= VAN_SLEEP_DECAY
        if self.sleep_amount < 0:
            self.sleep_amount = 0

        # 3. Atualiza visual da vinheta
        alpha_value = int((self.sleep_amount / self.max_sleep) * 255)
        self.dark_overlay.set_alpha(alpha_value)

    def draw(self):
        # --- Desenho da Transição (História) ---
        if self.transitioning:
            self.display_surface.fill(BLACK)
            
            # Calcula qual texto mostrar baseado no tempo
            # Divide o tempo total pelo número de frases
            time_passed = pygame.time.get_ticks() - self.transition_start_time
            time_per_line = self.transition_duration / len(self.story_lines)
            
            current_line_index = int(time_passed / time_per_line)
            
            # Garante que não estoure o índice da lista
            if current_line_index < len(self.story_lines):
                line = self.story_lines[current_line_index]
                
                # Desenha o texto centralizado
                text_surf = self.font_story.render(line, True, WHITE)
                rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                self.display_surface.blit(text_surf, rect)
            
            return

        # --- Desenho do Jogo Normal ---
        self.display_surface.blit(self.background, (0, 0))

        # Texto de instrução
        if self.sleep_amount < self.max_sleep * 0.8:
            text_surf = self.font.render("Pressione 'E' para dormir...", True, WHITE)
            rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80))
            self.display_surface.blit(text_surf, rect)

        # Barra de Progresso
        bar_width = 400
        bar_height = 30
        bar_x = (SCREEN_WIDTH - bar_width) // 2
        bar_y = 50
        
        pygame.draw.rect(self.display_surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        fill_width = (self.sleep_amount / self.max_sleep) * bar_width
        pygame.draw.rect(self.display_surface, (100, 100, 255), (bar_x, bar_y, fill_width, bar_height))

        # Vinheta (Escurece conforme enche)
        self.display_surface.blit(self.dark_overlay, (0, 0))