import pygame as pg
import math
from settings import *

class RayCasting:
    def __init__(self, game):
        self.game = game
        self.ray_casting_result = []
        self.objects_to_render = []
        self.textures = self.game.object_renderer.wall_texture

    def get_objects_to_render(self):
        self.objects_to_render.clear()
        pitch = getattr(self.game.player, 'pitch', 0)

        # Pobieramy świeczniki do systemu oświetlenia
        candles = [s for s in self.game.object_handler.sprite_list if
                   'candle' in getattr(s, 'path', '').lower() or 'candle' in s.__class__.__name__.lower()]

        for ray, values in enumerate(self.ray_casting_result):
            depth, proj_height, texture, offset = values

            # NOWY WARUNEK: Sprawdzamy, czy przy obecnym pochyleniu kamery ściana mieści się na ekranie,
            # czy też jest tak blisko, że całkowicie go zasłania (w pionie).
            if proj_height < HEIGHT + 2 * abs(pitch):
                # 1. ŚCIANA JEST DALEJ / MIEŚCI SIĘ: Skalujemy całą teksturę (brak jakichkolwiek zniekształceń!)
                wall_column = self.textures[texture].subsurface(
                    offset * (TEXTURE_SIZE - SCALE), 0, SCALE, TEXTURE_SIZE
                )
                proj_height = max(1, proj_height)
                wall_column = pg.transform.scale(wall_column, (SCALE, proj_height))
                wall_pos = (ray * SCALE, HALF_HEIGHT - proj_height // 2 + pitch)
            else:
                # 2. ŚCIANA JEST SUPER BLISKO: Przywracamy Twoje oryginalne, ostre kadrowanie (subsurface),
                # ale przesuwamy kadr w pionie na teksturze o wartość 'pitch', dzięki czemu perspektywa się nie psuje!
                texture_height = TEXTURE_SIZE * HEIGHT / proj_height

                # Matematyczna korekta pozycji Y kadru na teksturze uwzględniająca pitch
                top_y = HALF_TEXTURE_SIZE - texture_height / 2 - pitch * (TEXTURE_SIZE / proj_height)
                top_y = max(0, min(TEXTURE_SIZE - texture_height, top_y))  # Bezpiecznik przed wyjściem poza teksturę

                wall_column = self.textures[texture].subsurface(
                    offset * (TEXTURE_SIZE - SCALE), int(top_y), SCALE, int(texture_height)
                )
                wall_column = pg.transform.scale(wall_column, (SCALE, HEIGHT))
                wall_pos = (ray * SCALE, 0)

            # --- SYSTEM CIENIOWANIA I ŚWIATŁA OD ŚWIECZNIKÓW (Zostaje bez zmian) ---
            ray_angle = self.game.player.angle - HALF_FOV + ray * DELTA_ANGLE
            wall_x = self.game.player.x + depth * math.cos(ray_angle)
            wall_y = self.game.player.y + depth * math.sin(ray_angle)

            shadow_intensity = min(255, int(depth * 50))

            for candle in candles:
                dist_to_candle = math.hypot(wall_x - candle.x, wall_y - candle.y)
                if dist_to_candle < 2.0:
                    light_power = (2.0 - dist_to_candle) / 2.0
                    shadow_intensity -= int(light_power * 200)

            shadow_intensity = max(0, min(255, shadow_intensity))

            if shadow_intensity > 0:
                shadow_surf = pg.Surface(wall_column.get_size()).convert_alpha()
                shadow_surf.fill((0, 0, 0, shadow_intensity))
                wall_column.blit(shadow_surf, (0, 0))

            self.objects_to_render.append((depth, wall_column, wall_pos))

    def ray_cast(self):
        self.ray_casting_result = []
        ox, oy = self.game.player.pos
        x_map, y_map = self.game.player.map_pos

        texture_vert, texture_hor = 1, 1

        ray_angle = self.game.player.angle - HALF_FOV + 0.0001
        for ray in range(NUM_RAYS):
            sin_a = math.sin(ray_angle)
            cos_a = math.cos(ray_angle)

            #horizontals
            y_hor, dy = (y_map + 1, 1) if sin_a >0 else (y_map - 1e-6, -1)

            depth_hor = (y_hor - oy) / sin_a
            x_hor = ox + depth_hor * cos_a

            delta_depth = dy / sin_a
            dx = delta_depth * cos_a

            for i in range(MAX_DEPTH):
                tile_hor = int(x_hor), int(y_hor)
                if tile_hor in self.game.map.world_map:
                    texture_hor = self.game.map.world_map[tile_hor]
                    break
                x_hor += dx
                y_hor += dy
                depth_hor += delta_depth

            #verticals
            x_vert, dx = (x_map + 1,1) if cos_a >0 else (x_map - 1e-6, -1)

            depth_vert = (x_vert - ox) / cos_a
            y_vert = oy + depth_vert * sin_a

            delta_depth = dx / cos_a
            dy = delta_depth * sin_a

            for i  in range(MAX_DEPTH):
                tile_vert = int(x_vert), int(y_vert)
                if tile_vert in self.game.map.world_map:
                    texture_vert = self.game.map.world_map[tile_vert]
                    break
                x_vert += dx
                y_vert += dy
                depth_vert += delta_depth

            #depth, texture offset
            if depth_vert < depth_hor:
                depth, texture = depth_vert, texture_vert
                y_vert %= 1
                offset = y_vert if cos_a > 0 else (1 - y_vert)
            else:
                depth, texture = depth_hor, texture_hor
                x_hor %= 1
                offset = (1 - x_hor) if sin_a > 0 else x_hor

            #remove fishbowl effect
            depth *= math.cos(self.game.player.angle - ray_angle)

            #projection
            proj_height = SCREEN_DIST / (depth + 0.0001)

            #ray casting results
            self.ray_casting_result.append((depth, proj_height, texture, offset))

            ray_angle += DELTA_ANGLE

    def update(self):
        self.objects_to_render.clear()
        self.ray_cast()
        self.get_objects_to_render()


