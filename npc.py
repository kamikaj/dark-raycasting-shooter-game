import math
import random
from random import randint
from collections import deque
import pygame as pg

from sprite_objects import AnimatedSprite
from settings import *


class NPC(AnimatedSprite):
    def __init__(self, game, path='resources/sprites/npc/soldier/idle/0.png', pos=(10.5, 5.5),
                 scale=0.6, shift=0.38, animation_time=180):
        super().__init__(game, path, pos, scale, shift, animation_time)

        self.base_path = path.rsplit('/', 2)[0]
        self.idle_images = self.get_images(f'{self.base_path}/idle')
        self.walk_images = self.get_images(f'{self.base_path}/walk')
        self.attack_images = self.get_images(f'{self.base_path}/attack')
        self.pain_images = self.get_images(f'{self.base_path}/pain')
        self.death_images = self.get_images(f'{self.base_path}/death')

        self.attack_dist = 1.5
        self.speed = 0.002
        self.size = 0.2
        self.health = 100
        self.attack_damage = 10
        self.alive = True
        self.pain = False

        # Licznik klatek do bezpiecznego renderowania sekwencji śmierci
        self.death_frame_counter = 0

    def update(self):
        self.check_animation_time()
        self.get_sprite()
        self.run_logic()

    def animate_pain(self):
        self.animate(self.pain_images)
        if self.animation_trigger:
            self.pain = False

    def check_hit_in_npc(self):
        if self.game.player.shot:
            hitbox_width = self.sprite_half_width * 0.2
            if HALF_WIDTH - hitbox_width < self.screen_x < HALF_WIDTH + hitbox_width:
                if self.ray_cast_player_npc():
                    self.game.sound.npc_pain.play()
                    self.game.player.shot = False
                    self.pain = True

                    # Dynamiczne obrażenia z aktualnej  broni
                    self.health -= self.game.weapon.damage

                    if self.health <= 0:
                        self.alive = False
                        self.game.sound.get_player_voice()

    def run_logic(self):
        if self.alive:
            self.check_hit_in_npc()
            if self.pain:
                self.animate_pain()
            else:
                self.animate(self.idle_images)
        else:
            self.animate_death()

    def animate_death(self):
        if self.animation_trigger:
            if self.death_frame_counter < len(self.death_images) - 1:
                self.death_frame_counter += 1
                self.image = self.death_images[self.death_frame_counter]
            else:
                # Nagroda dla gracza
                if hasattr(self.game, 'score'):
                    self.game.score += 1
                else:
                    self.game.score = 1

                self.game.level_system.add_xp(35)
                self.game.object_handler.killed_counter += 1
                self.game.player.health = min(self.game.player.max_health, self.game.player.health + 10)

                self.respawn()

    def is_player_looking_at(self, x, y):
        """Sprawdza, czy punkt znajduje się w polu widzenia (FOV) gracza i czy nie jest zasłonięty ścianą"""
        dx = x - self.game.player.x
        dy = y - self.game.player.y
        distance = math.hypot(dx, dy)

        if distance < 3.5:
            return True

        angle_to_point = math.atan2(dy, dx)
        rel_angle = angle_to_point - self.game.player.angle
        rel_angle = (rel_angle + math.pi) % (2 * math.pi) - math.pi

        if abs(rel_angle) > (HALF_FOV + 0.2):
            return False

        steps = int(distance * 2)
        if steps == 0:
            return True

        for i in range(1, steps):
            t = i / steps
            cx = self.game.player.x + dx * t
            cy = self.game.player.y + dy * t
            if (int(cx), int(cy)) in self.game.map.world_map:
                return False

        return True

    def respawn(self):
        wall_padding = 0.35
        attempts = 0

        cols = self.game.map.cols
        rows = self.game.map.rows

        while attempts < 100:
            attempts += 1
            random_x = randint(1, cols - 2) + 0.5
            random_y = randint(1, rows - 2) + 0.5

            adjacent_tiles = [
                (int(random_x), int(random_y)),
                (int(random_x + wall_padding), int(random_y)),
                (int(random_x - wall_padding), int(random_y)),
                (int(random_x), int(random_y + wall_padding)),
                (int(random_x), int(random_y - wall_padding)),
            ]

            if any(tile in self.game.map.world_map for tile in adjacent_tiles):
                continue

            if not self.is_player_looking_at(random_x, random_y):
                self.x, self.y = random_x, random_y
                self.health = 100
                self.alive = True
                self.pain = False
                self.death_frame_counter = 0

                if len(self.idle_images) > 0:
                    self.image = self.idle_images[0]
                return

        self.x, self.y = PLAYER_POS
        self.health = 100
        self.alive = True
        self.pain = False
        self.death_frame_counter = 0
        if len(self.idle_images) > 0:
            self.image = self.idle_images[0]

    @property
    def map_pos(self):
        return int(self.x), int(self.y)

    def ray_cast_player_npc(self):
        if self.game.player.map_pos == self.map_pos:
            return True

        wall_dist_v, wall_dist_h = 0, 0
        player_dist_v, player_dist_h = 0, 0

        ox, oy = self.game.player.x, self.game.player.y
        x_map, y_map = self.game.player.map_pos

        ray_angle = self.theta

        # --- Zabezpieczeni przed dzieleniem przez 0 ---
        sin_a = math.sin(ray_angle)
        if sin_a == 0:
            sin_a += 1e-6

        cos_a = math.cos(ray_angle)
        if cos_a == 0:
            cos_a += 1e-6
        # ------------------------------------------------

        y_hor, dy = (y_map + 1, 1) if sin_a > 0 else (y_map - 1e-6, -1)
        depth_hor = (y_hor - oy) / sin_a
        x_hor = ox + depth_hor * cos_a
        delta_depth = dy / sin_a
        dx = delta_depth * cos_a

        for i in range(MAX_DEPTH):
            tile_hor = int(x_hor), int(y_hor)
            if tile_hor == self.map_pos:
                player_dist_h = depth_hor
                break
            if tile_hor in self.game.map.world_map:
                wall_dist_h = depth_hor
                break
            x_hor += dx
            y_hor += dy
            depth_hor += delta_depth

        x_vert, dx = (x_map + 1, 1) if cos_a > 0 else (x_map - 1e-6, -1)
        depth_vert = (x_vert - ox) / cos_a
        y_vert = oy + depth_vert * sin_a
        delta_depth = dx / cos_a
        dy = delta_depth * sin_a

        for i in range(MAX_DEPTH):
            tile_vert = int(x_vert), int(y_vert)
            if tile_vert == self.map_pos:
                player_dist_v = depth_vert
                break
            if tile_vert in self.game.map.world_map:
                wall_dist_v = depth_vert
                break
            x_vert += dx
            y_vert += dy
            depth_vert += delta_depth

        player_dist = max(player_dist_h, player_dist_v)
        wall_dist = max(wall_dist_h, wall_dist_v)

        if 0 < player_dist < wall_dist or (player_dist > 0 and not wall_dist):
            return True
        return False


class Monster1(NPC):
    def __init__(self, game, path='resources/sprites/npc/monster1/idle/0.png', pos=(10.5, 5.5)):
        super().__init__(game, path, pos, scale=0.9, shift=0.35, animation_time=150)

        self.walk_images = self.get_images(f'{self.base_path}/walk')
        self.health = 100
        self.attack_dist = 0.75
        self.speed = 0.001
        self.damage = 15

        self.is_attacking = False
        self.attack_frame_counter = 0
        self.total_attack_frames = len(self.attack_images)

    def run_logic(self):
        if not self.alive:
            self.animate_death()
            return

        self.check_hit_in_npc()

        if self.pain:
            self.animate_pain()
            return

        if self.is_attacking:
            self.animate_attack()
            return

        if self.dist < self.attack_dist:
            self.is_attacking = True
            self.attack_frame_counter = 0
            if len(self.attack_images) > 0:
                self.image = self.attack_images[0]
        elif self.ray_cast_player_npc() and self.dist < 12.0:
            self.state_walk()
        else:
            self.animate(self.idle_images)

    def state_walk(self):
        self.animate(self.walk_images)
        dx = self.game.player.x - self.x
        dy = self.game.player.y - self.y
        distance = math.hypot(dx, dy)

        # Bezpieczne pobieranie poziomu trudności
        difficulty = getattr(self.game, 'difficulty_multiplier', 1.0)

        if distance > 0:
            mx = (dx / distance) * self.speed * self.game.delta_time * difficulty
            my = (dy / distance) * self.speed * self.game.delta_time * difficulty

            padding = 0.15
            sign_x = 1 if mx > 0 else -1
            sign_y = 1 if my > 0 else -1

            check_x = int(self.x + mx + sign_x * padding)
            can_move_x = (check_x, int(self.y)) not in self.game.map.world_map

            check_y = int(self.y + my + sign_y * padding)
            can_move_y = (int(self.x), check_y) not in self.game.map.world_map

            if can_move_x:
                self.x += mx
            if can_move_y:
                self.y += my

    def animate_attack(self):
        if self.animation_trigger:
            if self.attack_frame_counter < self.total_attack_frames - 1:
                self.attack_images.rotate(-1)
                self.image = self.attack_images[0]
                self.attack_frame_counter += 1
            else:
                if self.dist <= self.attack_dist:
                    self.game.player.get_damage(self.damage)
                self.is_attacking = False
                self.attack_frame_counter = 0


class TeleportingMonster(NPC):
    def __init__(self, game, pos=(10.5, 3.5)):
        super().__init__(game, path='resources/sprites/npc/monster2/idle/0.png', pos=pos, scale=2.0, shift=0)

        self.walk_images = self.get_images(f'{self.base_path}/walk')
        self.attack_images = self.get_images(f'{self.base_path}/attack')
        self.pain_images = self.get_images(f'{self.base_path}/pain')
        self.death_images = self.get_images(f'{self.base_path}/death')

        self.health = 100
        self.jumpscare_damage = 60
        self.alive = True

        self.last_walk_frame_time = pg.time.get_ticks()
        self.walk_frame_interval = 1000
        self.walk_frame_index = 0
        self.walk_sequence_finished = False

        self.last_teleport_time = pg.time.get_ticks()
        self.teleport_cooldown = 4000

        self.has_spotted_player = False
        self.is_attacking = False
        self.is_pain_teleporting = False

    def teleport(self):
        mini_map = self.game.map.mini_map
        for _ in range(10):
            new_x = int(self.game.player.x + random.uniform(-8, 8))
            new_y = int(self.game.player.y + random.uniform(-8, 8))

            if 0 <= new_y < len(mini_map) and 0 <= new_x < len(mini_map[0]):
                if mini_map[new_y][new_x] == 0:
                    self.x = new_x + 0.5
                    self.y = new_y + 0.5
                    self.last_teleport_time = pg.time.get_ticks()

                    self.has_spotted_player = False
                    self.walk_sequence_finished = False
                    self.walk_frame_index = 0
                    self.is_attacking = False
                    self.is_pain_teleporting = False
                    return

    def trigger_jumpscare_attack(self):
        self.is_attacking = True

        if hasattr(self.game.sound, 'jumpscare'):
            self.game.sound.jumpscare.play()

        self.game.player.get_damage(self.jumpscare_damage)
        self.frame_counter = 0

    def check_hit_in_npc(self):
        if self.game.player.shot:
            hitbox_width = self.sprite_half_width * 0.1
            if HALF_WIDTH - hitbox_width < self.screen_x < HALF_WIDTH + hitbox_width:
                if self.ray_cast_player_npc():
                    self.game.sound.npc_pain.play()
                    self.game.player.shot = False
                    self.pain = True
                    self.health -= self.game.weapon.damage

                    if self.health <= 0:
                        self.alive = False
                        self.game.sound.get_player_voice()
                    else:
                        self.is_pain_teleporting = True

    def run_logic(self):
        if not self.alive:
            self.animate_death()
            return

        self.check_hit_in_npc()

        if self.pain:
            self.animate(self.pain_images)
            if self.animation_trigger:
                self.pain = False
                if self.is_pain_teleporting:
                    if hasattr(self.game.sound, 'teleport_after_pain'):
                        self.game.sound.teleport_after_pain.play()
                    self.teleport()
            return

        if self.is_attacking:
            self.animate(self.attack_images)
            if self.animation_trigger and self.frame_counter == 0:
                self.is_attacking = False
                self.teleport()
            return

        player_visible = self.ray_cast_player_npc()

        if player_visible:
            if not self.has_spotted_player:
                self.has_spotted_player = True
                if hasattr(self.game.sound, 'monster_spotted'):
                    self.game.sound.monster_spotted.play()

            if not self.walk_sequence_finished:
                current_time = pg.time.get_ticks()
                if current_time - self.last_walk_frame_time > self.walk_frame_interval:
                    self.last_walk_frame_time = current_time

                    if self.walk_frame_index < len(self.walk_images) - 1:
                        self.walk_frame_index += 1
                        # Konwersja deque do listy przed indeksem, aby zapobiec błędom typu TypeError
                        self.image = list(self.walk_images)[self.walk_frame_index]
                    else:
                        self.walk_sequence_finished = True
                        self.trigger_jumpscare_attack()
        else:
            current_time = pg.time.get_ticks()
            if current_time - self.last_teleport_time > self.teleport_cooldown:
                angle_to_monster = math.atan2(self.dy, self.dx)
                delta = abs(angle_to_monster - self.game.player.angle)
                if delta > 0.8 or self.dist > 7:
                    self.teleport()

            self.walk_frame_index = 0
            self.walk_sequence_finished = False
            if len(self.walk_images) > 0:
                self.image = self.walk_images[0]

    def update(self):
        self.check_animation_time()
        self.get_sprite()

        if self.is_attacking:
            self.screen_x = HALF_WIDTH

        self.run_logic()