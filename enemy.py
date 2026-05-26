import pygame
import math
from settings import *


class Enemy:
    def __init__(self, enemy_type, path, hp_multiplier=1.0, speed_multiplier=1.0):
        config = ENEMY_TYPES[enemy_type]
        self.type = enemy_type
        self.name = config["name"]
        self.max_hp = int(config["hp"] * hp_multiplier)
        self.hp = self.max_hp
        self.speed = config["speed"] * speed_multiplier
        self.reward = config["reward"]
        self.color = config["color"]
        self.size = config["size"]
        self.path = path
        self.path_index = 0
        self.x = float(path[0][0])
        self.y = float(path[0][1])
        self.alive = True
        self.reached_end = False
        self.slowed = False
        self.slow_timer = 0

    def update(self):
        if not self.alive:
            return

        if self.slowed:
            self.slow_timer -= 1
            if self.slow_timer <= 0:
                self.slowed = False

        if self.path_index >= len(self.path) - 1:
            self.reached_end = True
            self.alive = False
            return

        target = self.path[self.path_index + 1]
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        speed = self.speed * 0.5 if self.slowed else self.speed

        if distance < speed:
            self.x = float(target[0])
            self.y = float(target[1])
            self.path_index += 1
        else:
            self.x += (dx / distance) * speed
            self.y += (dy / distance) * speed

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def apply_slow(self, duration=120):
        self.slowed = True
        self.slow_timer = duration

    def draw(self, screen):
        if not self.alive:
            return

        pos = (int(self.x), int(self.y))

        # 身体
        pygame.draw.circle(screen, self.color, pos, self.size)
        pygame.draw.circle(screen, BLACK, pos, self.size, 2)

        # 减速特效
        if self.slowed:
            pygame.draw.circle(screen, LIGHT_BLUE, pos, self.size + 3, 2)

        # 血条
        bar_width = self.size * 2
        bar_height = 4
        bar_x = pos[0] - bar_width // 2
        bar_y = pos[1] - self.size - 8

        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
        pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)
