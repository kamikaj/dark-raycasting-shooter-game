from PIL.ImageChops import screen

import sound
from settings import *
import pygame as pg
import math

SCORE = 0

class Player:
    def __init__(self, game):
        self.game = game
        self.x, self.y = PLAYER_POS
        self.pitch = 0
        self.rel = 0
        self.angle = PLAYER_ANGLE
        self.shot = False
        self.max_health = 100
        self.health = 100  # Aktualne zdrowie gracza
        self.speed_bonus = 0

    def single_fire_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1 and not self.shot and not self.game.weapon.reloading:
                self.game.sound.shotgun.play()
                self.shot = True
                self.game.weapon.reloading = True

    def get_damage(self, damage):
        self.health -= damage
        self.game.sound.get_player_pain()
        if self.health <= 0:
            self.health = 0

    def movement(self):
        if self.game.level_system.menu_active:
            return

        sin_a = math.sin(self.angle)
        cos_a = math.cos(self.angle)
        dx, dy = 0, 0
        speed = (PLAYER_SPEED + self.speed_bonus) * self.game.delta_time
        speed_sin = speed * sin_a
        speed_cos = speed * cos_a

        keys = pg.key.get_pressed()
        if keys[pg.K_w]:
            dx += speed_cos
            dy += speed_sin
            #self.health -= 0.1  # TEST: życie powoli spada podczas chodzenia
        if keys[pg.K_s]:
            dx += -speed_cos
            dy += -speed_sin
        if keys[pg.K_a]:
            dx += speed_sin
            dy += -speed_cos
        if keys[pg.K_d]:
            dx += -speed_sin
            dy += speed_cos

        self.check_wall_collision(dx, dy)

        #if keys[pg.K_LEFT]:
        #    self.angle -= PLAYER_ROT_SPEED * self.game.delta_time
        #if keys[pg.K_RIGHT]:
        #    self.angle += PLAYER_ROT_SPEED * self.game.delta_time
        #self.angle %= math.tau  # tau = 2*pi

    def draw(self):
        # Pozycja gracza na mini-mapie
        mm_x = MINIMAP_OFFSET_X + self.x * MINIMAP_SCALE
        mm_y = MINIMAP_OFFSET_Y + self.y * MINIMAP_SCALE

        # Rysowanie linii kierunku (skróconej do rozmiarów mini-mapy)
        pg.draw.line(
            self.game.screen, 'yellow', (mm_x, mm_y),
            (mm_x + 15 * math.cos(self.angle), mm_y + 15 * math.sin(self.angle)), 2
        )
        # Rysowanie kropki gracza
        pg.draw.circle(self.game.screen, 'red', (mm_x, mm_y), 5)

        self.draw_crosshair(1600, 900)
        self.draw_health_pot()

    def draw_crosshair(self, width, height):
        # Kolor celownika
        crosshair_color = (255, 0, 0)  # Czerwony
        # Grubość linii
        line_width = 2
        # Długość linii
        crosshair_length = 30
        # Środek ekranu
        center_x = width // 2
        center_y = height // 2
        # Rysowanie linii poziomej
        pg.draw.line(self.game.screen, crosshair_color, (center_x - crosshair_length, center_y),
                     (center_x - 10, center_y), line_width)
        pg.draw.line(self.game.screen, crosshair_color, (center_x + 10, center_y),
                     (center_x + crosshair_length, center_y), line_width)
        # Rysowanie linii pionowej
        pg.draw.line(self.game.screen, crosshair_color, (center_x, center_y - crosshair_length),
                     (center_x, center_y - 10), line_width)
        pg.draw.line(self.game.screen, crosshair_color, (center_x, center_y + 10),
                     (center_x, center_y + crosshair_length), line_width)

    def draw_health_pot(self):
        # 1. Obliczamy, ile procent życia zostało (wartość od 0.0 do 1.0)
        health_ratio = max(0.0, min(1.0, self.health / self.max_health))
        # 2. Obliczamy wysokość paska wody w pikselach
        pot_diameter = HEALTH_POT_RADIUS * 2
        water_height = pot_diameter * health_ratio
        # 3. Rysujemy tło dzbanka
        pg.draw.circle(self.game.screen, (40, 10, 10), (HEALTH_POT_X, HEALTH_POT_Y), HEALTH_POT_RADIUS)
        # 4. Używamy mechanizmu CLIP, aby narysować czerwoną wodę tylko do określonej wysokości
        # Prostokąt wody zaczyna się od dołu dzbanka i idzie w górę
        clip_rect = pg.Rect(
            HEALTH_POT_X - HEALTH_POT_RADIUS,
            HEALTH_POT_Y + HEALTH_POT_RADIUS - water_height,
            pot_diameter,
            water_height
        )
        # Aktywujemy przycinanie ekranu do tego prostokąta
        self.game.screen.set_clip(clip_rect)
        # Rysujemy czerwoną wodę (zostanie przycięta przez clip_rect)
        pg.draw.circle(self.game.screen, (200, 0, 0), (HEALTH_POT_X, HEALTH_POT_Y), HEALTH_POT_RADIUS)
        # Dodatkowy jaśniejszy pasek na powierzchni wody (efekt fali/błysku)
        if water_height > 0:
            pg.draw.line(self.game.screen, (255, 100, 100),
                         (HEALTH_POT_X - HEALTH_POT_RADIUS, HEALTH_POT_Y + HEALTH_POT_RADIUS - water_height),
                         (HEALTH_POT_X + HEALTH_POT_RADIUS, HEALTH_POT_Y + HEALTH_POT_RADIUS - water_height), 3)
        # Wyłączamy przycinanie, aby reszta gry rysowała się normalnie
        self.game.screen.set_clip(None)
        # 5. Rysujemy ramkę / szkło dzbanka na samym wierzchu
        pg.draw.circle(self.game.screen, (150, 150, 150), (HEALTH_POT_X, HEALTH_POT_Y), HEALTH_POT_RADIUS, 4)


    def check_wall(self, x, y):
        return (x, y) not in self.game.map.world_map

    def check_wall_collision(self, dx, dy):
        scale = PLAYER_SIZE_SCALE / self.game.delta_time
        if self.check_wall(int(self.x + dx * scale), int(self.y)):
            self.x += dx
        if self.check_wall(int(self.x), int(self.y + dy * scale)):
            self.y += dy

    def mouse_control(self):

        if self.game.level_system.menu_active:
            return

        mx, my = pg.mouse.get_pos()
        # Sprawdzamy krawędzie dla X i dla Y (żeby kursor nie uciekł z okna)
        if mx < MOUSE_BORDER_LEFT or mx > MOUSE_BORDER_RIGHT or my < 100 or my > HEIGHT - 100:
            pg.mouse.set_pos([HALF_WIDTH, HALF_HEIGHT])

        # Pobieramy relatywny ruch myszy (rel_x, rel_y)
        rel_x, rel_y = pg.mouse.get_rel()

        # Ruch poziomy (bez zmian)
        self.rel = max(-MOUSE_MAX_REL, min(MOUSE_MAX_REL, rel_x))
        self.angle += self.rel * MOUSE_SENSITIVITY * self.game.delta_time
        self.angle %= math.tau

        # Ruch pionowy (Pitch)
        # Mnożnik 1200 kontroluje czułość. Możesz ją zmniejszyć (np. 800) lub zwiększyć (np. 1500)
        self.pitch -= rel_y * MOUSE_SENSITIVITY * 1200 * self.game.delta_time

        # Ograniczenie (Clamp), żeby gracz nie przesunął świata całkowicie poza ekran
        self.pitch = max(-350, min(350, self.pitch))

    def update(self):
        self.movement()
        self.mouse_control()

    @property
    def pos(self):
        return self.x, self.y

    @property
    def map_pos(self):
        return int(self.x), int(self.y)


