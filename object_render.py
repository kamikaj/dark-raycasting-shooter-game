import pygame as pg
import random
from settings import *


class ObjectRenderer:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.wall_texture = self.load_wall_textures()
        self.sky_offset = 0

        # --- generowanie nieba w python ---
        self.sky_image = pg.Surface((WIDTH, HEIGHT))
        self.sky_image.fill((0, 0, 0))

        for _ in range(72):
            star_x = random.randint(0, WIDTH - 1)
            star_y = random.randint(0, HEIGHT - 1)
            star_size = random.choice([1, 2])
            star_color = random.choice([
                (255, 255, 255),
                (240, 240, 255),
                (255, 255, 230)
            ])
            pg.draw.circle(self.sky_image, star_color, (star_x, star_y), star_size)

        # --- gradient podłogi ---
        self.base_floor_gradient = pg.Surface((1, HEIGHT))
        for y in range(HEIGHT):
            ratio = (y / HEIGHT) ** 1.5
            color = (
                int(FLOOR_COLOR[0] * ratio),
                int(FLOOR_COLOR[1] * ratio),
                int(FLOOR_COLOR[2] * ratio)
            )
            self.base_floor_gradient.set_at((0, y), color)

        self.base_floor_gradient = pg.transform.scale(self.base_floor_gradient, (WIDTH, HEIGHT))

    def draw(self):
        self.draw_background()
        self.render_game_objects()
        self.apply_grayscale_effect()

        if self.game.player.health <= 0:
            gray_screen = pg.transform.grayscale(self.screen)
            self.screen.blit(gray_screen, (0, 0))

    def draw_background(self):
        pitch = getattr(self.game.player, 'pitch', 0)

        # 1. Czyszczenie ekranu
        self.screen.fill((0, 0, 0))

        # 2. Ruch poziomy gwiazd
        self.sky_offset = (self.sky_offset + 4 * self.game.player.rel) % WIDTH
        sky_y = int(pitch - HALF_HEIGHT // 2)

        self.screen.blit(self.sky_image, (-self.sky_offset, sky_y))
        self.screen.blit(self.sky_image, (-self.sky_offset + WIDTH, sky_y))

        # 3. Rysowanie podlogi
        floor_y = int(HALF_HEIGHT + pitch)
        floor_height = int(HEIGHT - floor_y)

        # Zabezpieczenie (Clamp) przed błędami subsurface przy gwałtownych ruchach myszy
        floor_height = max(1, min(HEIGHT, floor_height))
        floor_y = HEIGHT - floor_height

        # Błyskawiczne wycięcie gotowego cienia z pamięci RAM
        floor_surf = self.base_floor_gradient.subsurface(0, 0, WIDTH, floor_height)
        self.screen.blit(floor_surf, (0, floor_y))

    def render_game_objects(self):
        all_objects = self.game.raycasting.objects_to_render
        list_objects = sorted(all_objects, key=lambda t: t[0], reverse=True)

        for depth, image, pos in list_objects:
            self.screen.blit(image, pos)

    @staticmethod
    def get_texture(path, res=(TEXTURE_SIZE, TEXTURE_SIZE)):
        texture = pg.image.load(path).convert_alpha()
        return pg.transform.scale(texture, res)

    @staticmethod
    def get_wall_texture(path, res=(TEXTURE_SIZE, TEXTURE_SIZE)):
        texture = pg.image.load(path).convert()
        return pg.transform.scale(texture, res)

    def load_wall_textures(self):
        return {
            1: self.get_wall_texture('resources/textures/1.png'),
            2: self.get_wall_texture('resources/textures/2.png'),
            3: self.get_wall_texture('resources/textures/3.png'),
            4: self.get_wall_texture('resources/textures/4.png'),
            5: self.get_wall_texture('resources/textures/5.png'),
        }

    def apply_grayscale_effect(self):
        health_ratio = self.game.player.health / self.game.player.max_health
        if health_ratio >= 1.0:
            return

        grayscale_intensity = int((1.0 - health_ratio) * 255)

        small_size = (self.screen.get_width() // 4, self.screen.get_height() // 4)
        small_surface = pg.Surface(small_size)

        small_surface.blit(pg.transform.scale(self.screen, small_size), (0, 0))
        gray_small = pg.transform.grayscale(small_surface)

        gray_surface = pg.transform.scale(gray_small, (self.screen.get_width(), self.screen.get_height()))
        gray_surface.set_alpha(grayscale_intensity)

        self.screen.blit(gray_surface, (0, 0))