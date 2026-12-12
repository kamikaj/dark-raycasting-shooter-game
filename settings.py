import math

# game settings
RES = WIDTH, HEIGHT = 1600, 900
HALF_WIDTH = WIDTH // 2
HALF_HEIGHT = HEIGHT // 2
FPS = 60

PLAYER_POS = 1.5, 1.5 #mini_map
PLAYER_ANGLE = 0
PLAYER_SPEED = 0.002
PLAYER_ROT_SPEED = 0.002
PLAYER_SIZE_SCALE = 60

WEAPON_DAMAGE = 25

MOUSE_SENSITIVITY = 0.0002
MOUSE_MAX_REL = 40
MOUSE_BORDER_LEFT = 300
MOUSE_BORDER_RIGHT = WIDTH - MOUSE_BORDER_LEFT

FLOOR_COLOR = (50, 50, 50)

FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = WIDTH // 6 #Modyfikacja na 4 zamiast 2 aby procesor miał mniej pracy
HALF_NUM_RAYS = NUM_RAYS // 2
DELTA_ANGLE = FOV / NUM_RAYS
MAX_DEPTH = 20

SCREEN_DIST = HALF_WIDTH / math.tan(HALF_FOV)
SCALE = WIDTH //NUM_RAYS

TEXTURE_SIZE = 256
HALF_TEXTURE_SIZE = TEXTURE_SIZE / 2

# ustawienia mini-mapy
MINIMAP_SCALE = 15
MINIMAP_OFFSET_X = 170
# 9 to liczba wierszy w Twojej tabeli mini_map
MINIMAP_OFFSET_Y = HEIGHT - (9 * MINIMAP_SCALE) - 90

# Ustawienia dzbanka ze zdrowiem (Prawy dolny róg)
HEALTH_POT_RADIUS = 60  # Promień dzbanka (całkowita wysokość/szerokość to 120 pikseli)
HEALTH_POT_X = WIDTH - HEALTH_POT_RADIUS - 170  # 40 pikseli od prawej krawędzi
HEALTH_POT_Y = HEIGHT - HEALTH_POT_RADIUS - 100 # 40 pikseli od dolnej krawędzi

# SYSTEM POZIOMU TRUDNOŚCI I CZASU
DIFFICULTY_INTERVAL = 15000  # Co ile ms (15 sekund) rośnie poziom trudności
ENEMY_SPEED_SCALE = 1.1      # O ile % rośnie prędkość wrogów z każdym poziomem
ENEMY_DAMAGE_SCALE = 1.15    # O ile % rosną obrażenia wrogów z każdym poziomem