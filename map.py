import pygame as pg
import random
from settings import *


class Map:
    def __init__(self, game):
        self.game = game
        self.cols = 16  # Szerokość mapy
        self.rows = 9  # Wysokość mapy
        self.mini_map = []
        self.world_map = {}
        self.generate_procedural_map()

    def generate_procedural_map(self):
        self.mini_map = [[1 for _ in range(self.cols)] for _ in range(self.rows)]

        # ---generowanie pokoju 3x3 ---
        room_x = random.choice([3, 5, 7, 9, 11])
        room_y = random.choice([3, 5])

        # Wytłaczanie przestrzeni 3x3 (zamieniana ścian na zera)
        for y in range(room_y, room_y + 3):
            for x in range(room_x, room_x + 3):
                self.mini_map[y][x] = 0
        # ---------------------------------------------

        # Algorytm drążenia korytarzy (DFS)
        visited = set()

        # Oznaczamy cały nasz pokój jako "odwiedzony" przez DFS.
        # Dzięki temu kret (DFS) nie wejdzie do środka pokoju i nie zepsuje jego kwadratowego kształtu,
        # ale będzie mógł doprowadzić korytarze bezpośrednio do jego krawędzi!
        for y in range(room_y, room_y + 3):
            for x in range(room_x, room_x + 3):
                visited.add((x, y))

        def carve_passages_from(cx, cy):
            visited.add((cx, cy))
            self.mini_map[cy][cx] = 0

            directions = [(0, 2), (2, 0), (0, -2), (-2, 0)]
            random.shuffle(directions)

            for dx, dy in directions:
                nx, ny = cx + dx, cy + dy
                if 0 < nx < self.cols - 1 and 0 < ny < self.rows - 1:
                    if (nx, ny) not in visited:
                        self.mini_map[cy + dy // 2][cx + dx // 2] = 0
                        carve_passages_from(nx, ny)

        # Uruchamiamy generowanie ze środka mapy
        carve_passages_from(1, 1)

        # Ponieważ pokój był zablokowany jako "odwiedzony", musimy ręcznie otworzyć przynajmniej jedno przejście,
        # aby gracz mógł do niego wejść z systemu korytarzy. Otwieramy losową ścianę z boku pokoju:
        # Wybieramy np. wejście od lewej strony pokoju:
        self.mini_map[room_y + 1][room_x - 1] = 0

        # 3. Dodatkowe losowe otwieranie przestrzeni (rozbijanie pojedynczych ścian)
        for y in range(1, self.rows - 1):
            for x in range(1, self.cols - 1):
                if self.mini_map[y][x] == 1 and random.random() < 0.2:
                    self.mini_map[y][x] = 0

                if self.mini_map[y][x] == 0:
                    continue
                self.mini_map[y][x] = random.choice([1, 2, 3, 4])

        # Gwarancja czystego startu dla gracza
        self.mini_map[1][1] = 0
        self.mini_map[1][2] = 0
        self.mini_map[2][1] = 0

        # Budowanie słownika world_map dla silnika raycastingowego
        self.get_map()

    def get_map(self):
        self.world_map.clear()
        for j, row in enumerate(self.mini_map):
            for i, value in enumerate(row):
                if value:
                    self.world_map[(i, j)] = value

    def draw(self):
        for pos in self.world_map:
            pg.draw.rect(
                self.game.screen,
                'darkgray',
                (MINIMAP_OFFSET_X + pos[0] * MINIMAP_SCALE,
                 MINIMAP_OFFSET_Y + pos[1] * MINIMAP_SCALE,
                 MINIMAP_SCALE, MINIMAP_SCALE),
                2
            )