import pygame as pg
import sys
from settings import *
from map import *
from player import *
from raycasting import *
from object_render import *
from sprite_objects import *
from object_handler import *
from weapon import *
from sound import *
from screen import *
from level_system import *


class Game:
    def __init__(self):
        pg.init()
        pg.mouse.set_visible(False)
        pg.event.set_grab(True)
        self.screen = pg.display.set_mode(RES)
        self.clock = pg.time.Clock()
        self.delta_time = 1

        # 1. ZASOBY ŁADOWANE TYLKO RAZ PRZY STARTZE APLIKACJI
        self.sound = Sound(self)
        self.object_renderer = ObjectRenderer(self)
        self.screens = GameScreens(self)

        self.game_over = False

        # --- ZMIENNE CZASU I REKORDU ---
        self.start_time = 0
        self.survival_time = 0  # Czas przetrwania w bieżącej grze (w sekundach)
        self.best_record = 0  # Najlepszy czas (rekord) w sekundach
        self.difficulty_level = 1  # Aktualny poziom trudności
        self.difficulty_multiplier = 1.0  # Mnożnik statystyk przeciwników

        self.new_game()

    def new_game(self):
        # 2. CZYSZCZENIE I REINSTANCJONOWANIE TYLKO ZMIENNYCH STANU GRAJĄCEGO
        self.map = Map(self)
        self.player = Player(self)
        self.score = 0
        self.level_system = LevelSystem(self)
        self.raycasting = RayCasting(self)
        self.object_handler = ObjectHandler(self)
        self.weapon = Weapon(self)
        self.game_over = False

        # RESET CZASU I TRUDNOŚCI DLA NOWEJ GRY
        self.start_time = pg.time.get_ticks()
        self.survival_time = 0
        self.difficulty_level = 1
        self.difficulty_multiplier = 1.0

    import math

    def update_difficulty(self):
        # 1. Obliczanie czasu gry
        elapsed_time = pg.time.get_ticks() - self.start_time
        self.survival_time = elapsed_time // 1000

        # 2. Obliczanie poziomu
        new_level = 1 + (elapsed_time // DIFFICULTY_INTERVAL)

        if new_level > self.difficulty_level:
            self.difficulty_level = new_level
            print(f"--- AWANS NA POZIOM TRUDNOŚCI: {self.difficulty_level} ---")

        # 3. ZWALNIAJĄCY WZROST TRUDNOŚCI (Logarytm naturalny)
        # Na początku rośnie szybko, a potem wygładza się i dąży do limitu MAX_MULTIPLIER
        MAX_MULTIPLIER = 2.2  # Maksymalny mnożnik
        GROWTH_RATE = 0.35  # szybkość wchodzenia na wyższy poziom (im mniejszy, tym wolniej)

        # Wzór: 1 + log(poziom) * współczynnik
        calculated_mult = 1.0 + math.log(self.difficulty_level) * GROWTH_RATE

        # Przycinamy wartość, aby prędkość nigdy nie przekroczyła ustalonego MAX_MULTIPLIER
        self.difficulty_multiplier = min(calculated_mult, MAX_MULTIPLIER)

        # 4. AKTUALIZACJA LICZBY WROGW NA MAPIE
        self.manage_enemy_spawns()

    def manage_enemy_spawns(self):
        """Zarządza liczbą potworów na podstawie obecnego poziomu trudności"""

        # Wyznaczenie docelowej liczby Monster1 w zależności od poziomu
        if self.difficulty_level >= 7:
            target_monster1_count = 3  # Od 7 poziomu: 3x Monster1
        elif self.difficulty_level >= 4:
            target_monster1_count = 2  # Od 4 poziomu: 2x Monster1
        else:
            target_monster1_count = 1  # Poziomy 1-3: 1x Monster1

        # Zliczamy ilu przeciwników tego typu aktualnie żyje na mapie
        current_monster1_count = sum(1 for npc in self.object_handler.npc_list if isinstance(npc, Monster1))

        # Jeśli jest ich za mało, dołączamy nowych do listy obiektów gry
        while current_monster1_count < target_monster1_count:
            # Tworzymy nowego potwora i natychmiast bezpiecznie go respawnujemy poza wzrokiem gracza
            new_monster = Monster1(self)
            new_monster.respawn()
            self.object_handler.add_npc(new_monster)
            current_monster1_count += 1

    def update(self):
        if not self.game_over:
            if self.level_system.menu_active:
                return

            # Aktualizacja trudności i czasu gry
            self.update_difficulty()

            self.player.update()
            self.raycasting.update()
            self.object_handler.update()

            if self.player.health <= 0:
                self.game_over = True
                # Zapisujemy najlepszy rekord
                if self.survival_time > self.best_record:
                    self.best_record = self.survival_time

                self.sound.theme.stop()
                self.sound.player_death.play()

        self.weapon.update()
        self.delta_time = self.clock.tick(FPS)
        pg.display.set_caption(f'{self.clock.get_fps() :.1f} FPS | Poziom Trudności: {self.difficulty_level}')

    def draw_hud(self):
        # Czcionka pygame
        font = pg.font.SysFont('arial', 24, bold=True)

        # Kolor szary (RGB: 180, 180, 180)
        GRAY = (180, 180, 180)

        # Formatowanie czasu gry (MM:SS)
        minutes = self.survival_time // 60
        seconds = self.survival_time % 60
        time_str = f"Czas: {minutes:02d}:{seconds:02d}"

        # Pobranie rekordu (jeśli istnieje, w przeciwnym razie domyślnie 0)
        best_record = getattr(self, 'best_record', 0)

        # Przygotowanie tekstów
        text_time = font.render(time_str, True, GRAY)
        text_level = font.render(f"Poziom trudności: {self.difficulty_level}", True, GRAY)
        text_record = font.render(f"Najlepszy czas: {best_record}s", True, GRAY)

        # Wyświetlenie napisów w lewym górnym rogu (z marginesem i odstępem pionowym)
        start_x = 170
        start_y = 50
        line_spacing = 28

        self.screen.blit(text_time, (start_x, start_y))
        self.screen.blit(text_level, (start_x, start_y + line_spacing))
        self.screen.blit(text_record, (start_x, start_y + line_spacing * 2))

    def draw(self):
        self.object_renderer.draw()
        self.weapon.draw()
        self.map.draw()
        self.player.draw()
        self.draw_hud()
        self.level_system.draw()
        pg.display.flip()

    def check_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                pg.quit()
                sys.exit()
            if self.level_system.menu_active:
                self.level_system.check_events(event)
            else:
                self.player.single_fire_event(event)

    def run(self):
        while True:
            # Menu Główne
            self.screens.menu_screen()

            # Reset stanu rozgrywki (błyskawiczny, bez ponownego czytania plików)
            self.new_game()

            pg.mouse.set_visible(False)
            pg.event.set_grab(True)

            # Pętla właściwej gry
            while not self.game_over:
                self.check_events()
                self.update()
                self.draw()

            # Ekran śmierci po wyjściu z pętli gry
            self.draw()
            pg.display.flip()
            pg.time.wait(100)
            self.screens.death_screen()

if __name__ == '__main__':
    game = Game()
    game.run()