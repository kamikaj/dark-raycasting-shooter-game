import pygame as pg
from settings import *


class GameScreens:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        # Inicjalizacja czcionek Pygame
        self.title_font = pg.font.SysFont('Arial', 80, bold=True)
        self.button_font = pg.font.SysFont('Arial', 30)

        # Definicje przycisków (x, y, szerokość, wysokość)
        self.start_btn = pg.Rect(WIDTH // 2 - 150, HEIGHT // 2, 300, 60)
        self.quit_btn = pg.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 80, 300, 60)
        self.respawn_btn = pg.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 50, 300, 60)

    def draw_button(self, rect, text, is_hovered):
        # Kolory w stylu Minecraft (szare, klockowate przyciski)
        base_color = (139, 139, 139) if is_hovered else (100, 100, 100)
        shadow_color = (50, 50, 50)
        border_color = (200, 200, 200)

        # Rysowanie przycisku z obwódką i cieniem
        pg.draw.rect(self.screen, shadow_color, (rect.x + 4, rect.y + 4, rect.width, rect.height))
        pg.draw.rect(self.screen, base_color, rect)
        pg.draw.rect(self.screen, border_color, rect, 3)

        # Tekst na przycisku
        text_surface = self.button_font.render(text, True, 'white')
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)

    def menu_screen(self):
        # Pętla ekranu startowego
        menu_running = True
        pg.mouse.set_visible(True)
        pg.event.set_grab(False)

        while menu_running:
            self.screen.fill((20, 20, 30))  # Ciemne tło menu

            # Pozycja myszy do efektu najechania (hover)
            mouse_pos = pg.mouse.get_pos()

            # Napis tytułowy
            title_surf = self.title_font.render('RAYCASTING GAME', True, (255, 215, 0))
            title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 4))
            self.screen.blit(title_surf, title_rect)

            # Rysowanie przycisków
            self.draw_button(self.start_btn, 'GRAJ', self.start_btn.collidepoint(mouse_pos))
            self.draw_button(self.quit_btn, 'WYJDŹ', self.quit_btn.collidepoint(mouse_pos))

            pg.display.flip()

            # Obsługa zdarzeń w menu
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    import sys;
                    sys.exit()
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    if self.start_btn.collidepoint(event.pos):
                        menu_running = False  # Uruchamia grę
                        pg.mouse.set_visible(False)
                        pg.event.set_grab(True)
                    if self.quit_btn.collidepoint(event.pos):
                        pg.quit()
                        import sys;
                        sys.exit()

    def death_screen(self):
        # Pętla ekranu śmierci (w stylu Minecraft)
        death_running = True
        pg.mouse.set_visible(True)
        pg.event.set_grab(False)

        # Tworzenie czerwonego, półprzezroczystego filtru na ekran
        #overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        #overlay.fill((150, 0, 0, 100))  # Czerwony kolor z przezroczystością 100/255

        while death_running:
            # Rysujemy zatrzymany stan gry, a na to nakładamy czerwony filtr
            #self.screen.blit(overlay, (0, 0))

            mouse_pos = pg.mouse.get_pos()

            # Wielki napis "Zginąłeś!" w stylu Minecraft
            death_surf = self.title_font.render('Zginąłeś!', True, 'white')
            death_rect = death_surf.get_rect(center=(WIDTH // 2, HEIGHT // 3))
            self.screen.blit(death_surf, death_rect)

            # Przycisk powrotu do menu
            self.draw_button(self.respawn_btn, 'Menu Główne', self.respawn_btn.collidepoint(mouse_pos))

            pg.display.flip()

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    import sys;
                    sys.exit()
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    if self.respawn_btn.collidepoint(event.pos):
                        death_running = False  # Wychodzi z ekranu śmierci i wraca do menu