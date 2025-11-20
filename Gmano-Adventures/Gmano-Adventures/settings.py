import pygame

# --- Tela ---
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# --- Mundo ---
LEVEL_WIDTH_LONG = 9000  # Fase 2 e 3 (Mundo Grande)
LEVEL_WIDTH_BOSS = 1280   # Arena do Boss (Uma tela só)
GROUND_HEIGHT = 40

# --- Cores Gerais ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# --- Cores de Fallback (Se faltar imagem) ---
# Fase 2 (Caxias)
COLOR_F2_I1 = (255, 105, 180)  # Meninas (Rosa)
COLOR_F2_I2 = (50, 50, 50)     # Bandidos (Cinza)
COLOR_F2_I3 = (200, 0, 0)      # Carros (Vermelho)

# Fase 3 (Gotardo)
COLOR_F3_I1 = (255, 255, 0)    # Banana (Amarelo)
COLOR_F3_I2 = (0, 255, 0)      # Cobra (Verde)
COLOR_F3_I3 = (139, 69, 19)    # Pitbull Comum (Marrom)
COLOR_BOSS = (70, 30, 0)       # Pitbull Gigante (Marrom Escuro)

COLOR_SHADOW = (0, 0, 0, 128)

# --- Física Player ---
PLAYER_ACC = 0.5
PLAYER_FRICTION = -0.12
PLAYER_GRAVITY = 0.8
PLAYER_JUMP_STRENGTH = -18
PLAYER_JUMP_CUTOFF = -5
PLAYER_MAX_SPEED = 7
PLAYER_MAX_HEALTH = 3

# --- Fase 1 (Van) ---
VAN_SLEEP_MAX = 100
VAN_SLEEP_INCREASE = 8
VAN_SLEEP_DECAY = 0.3