from sprite_objects import *
from npc import *
import random


class ObjectHandler:
    def __init__(self, game):
        self.game = game
        self.sprite_list = []
        self.npc_list = []
        self.medkit_list = []
        self.npc_sprite_path = 'resources/sprites/npc/'
        self.static_sprite_path = 'resources/sprites/static_sprites/'
        self.animated_sprite_path = 'resources/sprites/animated_sprites/'

        # --- LICZNIK POKONANYCH POSTACI ---
        self.killed_counter = 0

        self.spawn_objects()

    def spawn_objects(self):
        self.sprite_list.clear()
        self.npc_list.clear()

        empty_cells = []
        for y, row in enumerate(self.game.map.mini_map):
            for x, val in enumerate(row):
                if val == 0 and (x > 2 or y > 2):
                    empty_cells.append((x, y))

        # --- SPAWNOWANIE POTWORÓW W RÓŻNYCH MIEJSCACH ---
        if len(empty_cells) >= 2:
            # Losowanie pozycji dla Monster 1
            m1_cell = random.choice(empty_cells)
            empty_cells.remove(m1_cell)
            self.add_npc(Monster1(self.game, path='resources/sprites/npc/monster1/idle/0.png', pos=(m1_cell[0] + 0.5, m1_cell[1] + 0.5)))

            # Losowanie pozycji dla Monster 2
            m2_cell = random.choice(empty_cells)
            empty_cells.remove(m2_cell)
            self.add_npc(TeleportingMonster(self.game, pos=(m2_cell[0] + 0.5, m2_cell[1] + 0.5)))
        else:
            # Awaryjny spawn w jednym miejscu, jeśli mapa jest za mała
            self.add_npc(Monster1(self.game, path='resources/sprites/npc/monster1/idle/0.png', pos=(1.5, 1.5)))
            self.add_npc(TeleportingMonster(self.game, pos=(2.5, 1.5)))

        # Losujemy NPC (zostałe miejsca)
        num_npcs = max(1, int(len(empty_cells) * 0.2))
        npc_cells = random.sample(empty_cells, min(len(empty_cells), num_npcs))
        for cell in npc_cells:
            empty_cells.remove(cell)

        # Spawnowanie apteczek
        if empty_cells:
            medkit_cell = random.choice(empty_cells)
            self.medkit_list.append(Medkit(self.game, pos=(medkit_cell[0] + 0.5, medkit_cell[1] + 0.5)))
            empty_cells.remove(medkit_cell)

        # Losowe spawnowanie świeczników
        num_sprites = min(5, len(empty_cells))
        sprite_cells = random.sample(empty_cells, num_sprites)
        for cell_x, cell_y in sprite_cells:
            self.add_sprite(HarmingCandle(self.game, pos=(cell_x + 0.5, cell_y + 0.5)))

    def update(self):
        for npc in self.npc_list:
            npc.update()

        for sprite in self.sprite_list:
            sprite.update()

        for medkit in self.medkit_list[:]:
            medkit.update()

    def add_npc(self, npc):
        self.npc_list.append(npc)

    def add_sprite(self, sprite):
        self.sprite_list.append(sprite)

    def respawn_medkit(self, medkit_instance):
        # Usuwamy starą apteczkę z listy
        if medkit_instance in self.medkit_list:
            self.medkit_list.remove(medkit_instance)

        # Szukamy aktualnie wolnych miejsc na mapie (bez ścian i z dala od pozycji gracza)
        empty_cells = []
        player_x, player_y = self.game.player.map_pos

        for y, row in enumerate(self.game.map.mini_map):
            for x, val in enumerate(row):
                # Nie chcemy, aby apteczka pojawiła się bezpośrednio pod nogami gracza
                if val == 0 and (abs(x - player_x) > 1 or abs(y - player_y) > 1):
                    empty_cells.append((x, y))

        # Jeśli znaleźliśmy wolne miejsce, stawiamy tam nową apteczkę
        if empty_cells:
            new_cell = random.choice(empty_cells)
            pos = (new_cell[0] + 0.5, new_cell[1] + 0.5)
            self.medkit_list.append(Medkit(self.game, pos=pos))