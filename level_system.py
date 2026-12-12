import pygame as pg

import object_render
from settings import *

class LevelSystem:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.level = 1
        self.xp = 0
        self.xp_needed = 100  # Ile XP potrzeba na poziom 2

        # Flaga pauzy gry na czas wyboru ulepszenia
        self.menu_active = False

        # Czcionki
        self.font = pg.font.SysFont('Arial', 22, bold=True)
        self.title_font = pg.font.SysFont('Arial', 36, bold=True)

        # Definicje przycisków ulepszeń (x, y, szerokość, wysokość)
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        self.btn_hp = pg.Rect(center_x - 200, center_y - 80, 400, 50)
        self.btn_dmg = pg.Rect(center_x - 200, center_y, 400, 50)
        self.btn_speed = pg.Rect(center_x - 200, center_y + 80, 400, 50)

    def add_xp(self, amount):
        if self.menu_active:
            return
        self.xp += amount
        if self.xp >= self.xp_needed:
            self.xp -= self.xp_needed
            self.level += 1
            self.xp_needed = int(self.xp_needed * 1.4)  # Każdy kolejny poziom wymaga więcej XP

            # Aktywujemy menu ulepszeń i uwalniamy myszkę
            self.menu_active = True
            pg.mouse.set_visible(True)
            pg.event.set_grab(False)

    def get_bar_color(self):
        """Generuje kolor tęczy na podstawie poziomu za pomocą systemu HSV"""
        color = pg.Color(0)
        if self.level <= 3:
            hue = 0  # Czysty czerwony dla poziomów 1, 2, 3
        else:
            # Przesuwamy odcień (Hue) w prawo na palecie barw od poziomu 4 w górę.
            # 280 to kolor fioletowy/indygo w Pygame.
            hue = min(280, (self.level - 3) * 35)

        # Ustawiamy parametry HSVA: (Odcień, Nasycenie, Jasność, Alfa)
        color.hsva = (hue, 100, 100, 100)
        return color

    def check_events(self, event):
        """Obsługa kliknięć w menu ulepszeń"""
        if not self.menu_active:
            return

        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pg.mouse.get_pos()

            # 1. Wybór Zdrowia
            if self.btn_hp.collidepoint(mouse_pos):
                self.game.player.max_health += 20
                self.game.player.health = self.game.player.max_health  # Leczymy do pełna
                self.close_menu()

            # 2. Wybór Obrażeń
            elif self.btn_dmg.collidepoint(mouse_pos):
                self.game.weapon.damage += 15  # Zwiększamy moc strzelby
                self.close_menu()

            # 3. Wybór Szybkości
            elif self.btn_speed.collidepoint(mouse_pos):
                # Dodajemy stałą premię do prędkości gracza
                self.game.player.speed_bonus += 0.0002
                self.close_menu()

    def close_menu(self):
        """Zamyka menu i wraca do trybu gry"""
        self.menu_active = False
        pg.mouse.set_visible(False)
        pg.event.set_grab(True)

    def draw(self):
        # --- RYSOWANIE PASKA NA DOLE EKRANU ---
        bar_width = WIDTH - 100
        bar_height = 25
        bar_x = 50 * 3
        bar_y = HEIGHT - 45 * 1.65

        # Tło paska (ciemnoszare)
        pg.draw.rect(self.screen, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height))

        # Wypełnienie paska (obliczanie procentu XP)
        xp_ratio = min(1.0, self.xp / self.xp_needed)
        fill_width = int(bar_width * xp_ratio)
        if fill_width > 0:
            pg.draw.rect(self.screen, self.get_bar_color(), (bar_x, bar_y, fill_width, bar_height))

        # Obwódka paska
        pg.draw.rect(self.screen, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 2)

        # Tekst na pasku
        txt = f"POZIOM {self.level}  |  XP: {self.xp} / {self.xp_needed}"
        txt_surf = self.font.render(txt, True, (255, 255, 255))
        txt_rect = txt_surf.get_rect(center=(WIDTH // 2, bar_y + bar_height // 2))
        self.screen.blit(txt_surf, txt_rect)

        # --- RYSOWANIE MENU ULEPSZEŃ (NAKŁADKA) ---
        if self.menu_active:
            # Półprzezroczyste tło przyciemniające rozgrywkę
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            # Nagłówek
            title_surf = self.title_font.render("AWANS! WYBIERZ ULEPSZENIE:", True, (255, 215, 0))
            title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 160))
            self.screen.blit(title_surf, title_rect)

            # Sprawdzamy pozycję myszy do efektu "hover" (podświetlenia)
            m_pos = pg.mouse.get_pos()

            # Przycisk HP
            bg_hp = (120, 30, 30) if self.btn_hp.collidepoint(m_pos) else (80, 20, 20)
            pg.draw.rect(self.screen, bg_hp, self.btn_hp)
            pg.draw.rect(self.screen, (255, 255, 255), self.btn_hp, 2)
            txt_hp = self.font.render(f"Zwiększ Maksymalne HP (+20) | Aktualne: {self.game.player.max_health}", True,
                                      (255, 255, 255))
            self.screen.blit(txt_hp, txt_hp.get_rect(center=self.btn_hp.center))

            # Przycisk DMG
            bg_dmg = (120, 80, 20) if self.btn_dmg.collidepoint(m_pos) else (80, 50, 10)
            pg.draw.rect(self.screen, bg_dmg, self.btn_dmg)
            pg.draw.rect(self.screen, (255, 255, 255), self.btn_dmg, 2)
            txt_dmg = self.font.render(f"Zwiększ Obrażenia (+15) | Aktualne: {self.game.weapon.damage}", True,
                                       (255, 255, 255))
            self.screen.blit(txt_dmg, txt_dmg.get_rect(center=self.btn_dmg.center))

            # Przycisk SPEED
            bg_spd = (30, 80, 120) if self.btn_speed.collidepoint(m_pos) else (20, 50, 80)
            pg.draw.rect(self.screen, bg_spd, self.btn_speed)
            pg.draw.rect(self.screen, (255, 255, 255), self.btn_speed, 2)
            txt_spd = self.font.render("Zwiększ Prędkość Ruchu", True, (255, 255, 255))
            self.screen.blit(txt_spd, txt_spd.get_rect(center=self.btn_speed.center))

