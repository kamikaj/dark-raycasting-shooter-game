import os
import math
from collections import deque
import pygame as pg
from settings import *

class SpriteObject:
    def __init__(self, game, path='resources/sprites/static_sprites/candlebra.png',
                 pos=(10.5, 3.5), scale = 0.7, shift = 0.27):
        self.game = game
        self.player = game.player
        self.x, self.y = pos
        self.image = pg.image.load(path).convert_alpha()
        self.IMAGE_WIDTH = self.image.get_width()
        self.IMAGE_HALF_WIDTH = self.image.get_width() // 2
        self.IMAGE_RATIO = self.IMAGE_WIDTH / self.image.get_height()
        self.dx, self.dy, self.theta, self.screen_x, self.dist, self.norm_dist = 0, 0, 0, 0, 1, 1
        self.sprite_half_width = 0
        self.SPRITE_SCALE = scale
        self.SPRITE_HEIGHT_SHIFT = shift

    def apply_shade(self, image):
        # Obliczamy stopień przyciemnienia na podstawie odległości (im dalej, tym ciemniej)
        # 255 to pełna jasność, 0 to pełna czerń
        shade = max(0, min(255, 255 - int(self.norm_dist * 40)))

        # Tworzymy kolor przyciemnienia
        shade_color = (shade, shade, shade)

        # Tworzymy kopię, by nie modyfikować oryginału w pamięci
        shaded_image = image.copy()

        # Mnożymy kolory powierzchni przez kolor przyciemnienia (zachowując alfę)
        shaded_image.fill(shade_color, special_flags=pg.BLEND_RGB_MULT)
        return shaded_image

    def get_sprite_projection(self):
        proj = SCREEN_DIST / self.norm_dist * self.SPRITE_SCALE
        proj_width, proj_height = proj * self.IMAGE_RATIO, proj

        image = pg.transform.scale(self.image, (proj_width, proj_height))

        # --- LOGIKA PRZYCIEMNIANIA ---
        # Jeśli obiekt nie jest świecznikiem (Candlebra), przyciemniamy go
        # Sprawdzamy nazwę klasy, aby wykluczyć świeczniki
        if not isinstance(self, HarmingCandle) and not (isinstance(self, AnimatedSprite) and "light" in self.path):
            image = self.apply_shade(image)
        # -----------------------------

        self.sprite_half_width = proj_width // 2
        height_shift = proj_height * self.SPRITE_HEIGHT_SHIFT

        pitch = getattr(self.player, 'pitch', 0)
        pos = self.screen_x - self.sprite_half_width, HALF_HEIGHT - proj_height // 2 + height_shift + pitch

        self.game.raycasting.objects_to_render.append((self.norm_dist, image, pos))

    def get_sprite(self):
        dx = self.x - self.player.x
        dy = self.y - self.player.y
        self.dx, self.dy = dx, dy
        self.theta = math.atan2(dy, dx)

        delta = self.theta - self.player.angle
        if(dx > 0 and self.player.angle > math.pi) or (dx < 0 and dy < 0):
            delta += math.tau
        delta_rays = delta / DELTA_ANGLE
        self.screen_x = (HALF_NUM_RAYS + delta_rays) * SCALE

        self.dist = math.hypot(dx, dy)
        self.norm_dist = self.dist * math.cos(delta)

        # --- DODAJEMY PRINT DO DEBUGOWANIA ---
        #if isinstance(self, Medkit):
          #  print(f"Butelka - Screen X: {self.screen_x}, Norm Dist: {self.norm_dist}")

        if(-self.IMAGE_HALF_WIDTH < self.screen_x < (WIDTH + self.IMAGE_HALF_WIDTH) and self.norm_dist > 0.5):
            self.get_sprite_projection()

    def update(self):
        self.get_sprite()


class AnimatedSprite(SpriteObject):
    def __init__(self, game, path='resources/sprites/animated_sprites/green_light/0.png', pos=(11.5,3.5),
                 scale = 0.8, shift = 0.15, animated_time=120):
        super().__init__(game, path, pos, scale, shift)
        self.animation_time = animated_time
        self.path = path.rsplit('/', 1)[0]
        self.images = self.get_images(self.path)
        self.animation_time_prev = pg.time.get_ticks()
        self.animation_trigger = False

    def update(self):
        super().update()
        self.check_animation_time()
        self.animate(self.images)

    def animate(self, images):
        if self.animation_trigger:
            images.rotate(-1)
            self.image = images[0]

    def check_animation_time(self):
        self.animation_trigger = False
        time_now = pg.time.get_ticks()
        if time_now - self.animation_time_prev > self.animation_time:
            self.animation_time_prev = time_now
            self.animation_trigger = True

    def get_images(self, path):
        images = deque()
        for file_name in os.listdir(path):
            if os.path.isfile(os.path.join(path, file_name)):
                img = pg.image.load(path + '/' + file_name).convert_alpha()
                images.append(img)
        return images # <-- POPRAWKA: Przesunięte poza pętlę for


class Medkit(SpriteObject):
    def __init__(self, game, pos=(3.5, 1.5)):
        # Butelka stoi stabilnie (shift=0.5, scale=0.8)
        super().__init__(game, path='resources/sprites/static_sprites/medkit.png',
                         pos=pos, scale=0.8, shift=0.5)

    def update(self):
        super().update()
        self.check_pickup()

    def check_pickup(self):
        if self.dist < 0.6:
            heal_amount = self.game.player.max_health * 0.5
            self.game.player.health = min(self.game.player.max_health, self.game.player.health + heal_amount)
            self.game.object_handler.respawn_medkit(self)


# <-- POPRAWKA: Wyciągnięte jako oddzielna klasa bez tabulacji
class HarmingCandle(SpriteObject):
    def __init__(self, game, pos=(10.5, 5.5)):
        # Ścieżka do Twojej standardowej tekstury świecznika, skala 0.7 i shift 0.27 zgrają się z oryginałem
        super().__init__(game, path='resources/sprites/static_sprites/candlebra.png',
                         pos=pos, scale=0.7, shift=0.27)
        self.damage_cooldown = 1000  # Czas ochrony w ms
        self.last_damage_time = 0

    def update(self):
        super().update()
        self.check_damage()

    def check_damage(self):
        current_time = pg.time.get_ticks()
        if self.dist < 0.2 and current_time - self.last_damage_time > self.damage_cooldown:
            self.game.player.get_damage(10)
            self.last_damage_time = current_time