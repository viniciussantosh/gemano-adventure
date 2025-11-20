import pygame
import sys
import logging
import random
from settings import *
from database import DatabaseHandler
from camera import Camera

# --- Imports Protegidos ---
try:
    from levels.level_plataform import Cenario
    from levels.level_van import LevelVan
    from sprites.player import Player
    from sprites.enemies import Inimigo1, Inimigo2, Inimigo3
    from sprites.boss import Boss
except ImportError as e:
    print(f"Erro Crítico de Importação: {e}")
    sys.exit()

class Game:
    def __init__(self):
        # 1. Inicialização
        pygame.init()
        logging.basicConfig(level=logging.INFO)
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Gemano Adventures: A Saga Completa")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 2. Banco de Dados e Fontes
        self.db = DatabaseHandler()
        self.font = pygame.font.Font(None, 36)
        self.font_big = pygame.font.Font(None, 64)
        
        # 3. Estado Inicial
        self.level_van = LevelVan(self)
        self.game_state = "MENU"
        self.player_name = "Gemano"

    def change_state(self, new_state):
        logging.info(f"Mudando estado para: {new_state}")
        self.game_state = new_state
        
        if new_state == "FASE_2":
            self.start_platform("CAXIAS")
        elif new_state == "FASE_3":
            self.start_platform("GOTARDO")
        elif new_state == "BOSS":
            self.start_boss_arena()
        elif new_state in ["GAME_OVER", "VICTORY"]:
            if hasattr(self, 'player'):
                self.db.save_score(self.player_name, self.player.score)

    def start_platform(self, map_type):
        # Configura Fase 2 ou 3
        self.fase_num = 2 if map_type == "CAXIAS" else 3
        
        self.cenario = Cenario(map_type)
        self.all = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.plats = self.cenario.platforms
        
        ground = self.cenario.get_ground_top_y()
        
        # Preserva score e vida se o player já existir
        prev_s = self.player.score if hasattr(self, 'player') else 0
        prev_hp = self.player.current_health if hasattr(self, 'player') else PLAYER_MAX_HEALTH
        
        self.player = Player(ground, 100)
        self.player.score = prev_s
        self.player.current_health = prev_hp
        
        self.all.add(self.player, *self.plats)
        
        self.camera = Camera(LEVEL_WIDTH_LONG, SCREEN_HEIGHT)
        self.next_spawn = 600 # Início do spawn dinâmico

    def start_boss_arena(self):
        # Configura Arena do Boss
        self.cenario = Cenario("ARENA")
        self.all = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.plats = self.cenario.platforms
        ground = self.cenario.get_ground_top_y()
        
        # Player na esquerda
        self.player.pos.x = 150
        self.player.pos.y = ground
        self.player.rect.midbottom = (150, ground)
        self.all.add(self.player, *self.plats)
        
        # Boss na direita
        self.boss = Boss(SCREEN_WIDTH - 200, ground, self.player)
        self.enemies.add(self.boss)
        self.all.add(self.boss)
        
        # Câmera fixa
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)

    def spawn_random(self):
        # Gera inimigos proceduralmente
        x = self.next_spawn
        g = self.cenario.get_ground_top_y()
        chance = random.randint(0, 100)
        fase = self.fase_num
        
        if fase == 2:
            if chance < 50: en = Inimigo1(x, g, self.player, 2)
            elif chance < 80: en = Inimigo2(x, g, self.player, 2)
            else: en = Inimigo3(x, g, self.player, 2)
        else:
            # Fase 3 tem bananas com X aleatório
            if chance < 60: en = Inimigo1(random.randint(300, LEVEL_WIDTH_LONG), g, self.player, 3)
            elif chance < 90: en = Inimigo2(x, g, self.player, 3)
            else: en = Inimigo3(x, g, self.player, 3)
            
        self.enemies.add(en)
        self.all.add(en)

    def events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT: self.running = False
            
            if self.game_state == "MENU":
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN: self.change_state("FASE_1")
                    if e.key == pygame.K_r: self.game_state = "RANKING"
            
            elif self.game_state == "FASE_1":
                self.level_van.handle_event(e)
            
            elif self.game_state in ["FASE_2", "FASE_3", "BOSS"]:
                if e.type == pygame.KEYDOWN and e.key == pygame.K_w: self.player.jump()
                if e.type == pygame.KEYUP and e.key == pygame.K_s: self.player.jump_cut()
            
            elif self.game_state in ["GAME_OVER", "VICTORY", "RANKING"]:
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: self.game_state = "MENU"

    def update(self):
        if self.game_state == "FASE_1":
            self.level_van.update()
            
        elif self.game_state in ["FASE_2", "FASE_3", "BOSS"]:
            self.all.update()
            self.camera.update(self.player)
            
            # Spawn Infinito (exceto no Boss)
            if self.game_state != "BOSS":
                if self.player.pos.x + SCREEN_WIDTH > self.next_spawn:
                    if self.next_spawn < LEVEL_WIDTH_LONG:
                        self.spawn_random()
                        self.next_spawn += random.randint(400, 700)
            
            # Colisões
            # 1. Plataformas
            hits = pygame.sprite.spritecollide(self.player, self.plats, False)
            for plat in hits:
                if self.player.vel.y > 0 and self.player.rect.bottom < plat.rect.bottom:
                    self.player.pos.y = plat.rect.top
                    self.player.vel.y = 0; self.player.on_ground = True

            # 2. Inimigos
            hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
            for en in hits:
                if self.player.vel.y > 0 and self.player.rect.bottom < en.rect.centery + 20:
                    en.take_damage(1); 
                    self.player.vel.y = -10
                    self.player.add_score(100)
                else:
                    self.player.take_damage(1)
                    knock = -1 if self.player.vel.x > 0 else 1
                    self.player.pos.x += knock * 60
                    self.player.vel.x = 0

            if not self.player.is_alive: self.change_state("GAME_OVER")
            
            # Progressão de Fases
            if self.game_state == "FASE_2" and self.player.pos.x > LEVEL_WIDTH_LONG - 200:
                self.change_state("FASE_3")
            
            if self.game_state == "FASE_3" and self.player.pos.x > LEVEL_WIDTH_LONG - 200:
                self.change_state("BOSS")
                
            if self.game_state == "BOSS" and len(self.enemies) == 0:
                self.change_state("VICTORY")

    def draw(self):
        self.screen.fill(BLACK)
        
        if self.game_state == "MENU":
            t1 = self.font_big.render("GEMANO ADVENTURES", True, GREEN)
            t2 = self.font.render("ENTER: Iniciar | R: Ranking", True, WHITE)
            self.screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH//2, 200)))
            self.screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH//2, 400)))
            
        elif self.game_state == "RANKING":
            self.draw_ranking()
            
        elif self.game_state == "FASE_1": 
            self.level_van.draw()
            
        elif self.game_state in ["FASE_2", "FASE_3", "BOSS"]:
            if self.cenario.background_image: 
                self.screen.blit(self.cenario.background_image, (0,0))
                
            for en in self.enemies:
                if isinstance(en, Inimigo1): en.draw_shadow(self.screen, self.camera)
                
            for s in self.all:
                self.screen.blit(s.image, self.camera.apply(s))
                if isinstance(s, Boss): s.draw_health(self.screen, self.camera)
                
            h = self.font.render(f"HP: {self.player.current_health} | PTS: {self.player.score}", True, WHITE)
            self.screen.blit(h, (20, 20))
            
        elif self.game_state in ["GAME_OVER", "VICTORY"]:
            color = RED if self.game_state=="GAME_OVER" else GREEN
            msg = "VOCÊ MORREU" if self.game_state=="GAME_OVER" else "VITÓRIA!"
            t1 = self.font_big.render(msg, True, color)
            t2 = self.font.render(f"Score Final: {self.player.score} - [ESC] Menu", True, WHITE)
            self.screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)))
            self.screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60)))

        pygame.display.flip()

    def draw_ranking(self):
        t = self.font_big.render("RANKING", True, YELLOW)
        self.screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, 100)))
        y = 200
        # Busca os 5 melhores
        scores = self.db.get_top_scores()
        if not scores:
            t = self.font.render("Nenhum recorde salvo.", True, WHITE)
            self.screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, y)))
        else:
            for n, s, d in scores:
                txt = self.font.render(f"{n} .... {s} ({d})", True, WHITE)
                self.screen.blit(txt, txt.get_rect(center=(SCREEN_WIDTH//2, y)))
                y+=40
                
        foot = self.font.render("[ESC] Voltar", True, RED)
        self.screen.blit(foot, foot.get_rect(center=(SCREEN_WIDTH//2, 600)))

    # --- ESTE É O MÉTODO QUE FALTAVA ---
    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.events()
            self.update()
            self.draw()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    Game().run()