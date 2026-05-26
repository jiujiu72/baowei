import pygame
import math
from settings import *


class Bullet:
    def __init__(self, x, y, target, damage, color, is_ice=False):
        self.x = x
        self.y = y
        self.target = target
        self.damage = damage
        self.color = color
        self.speed = 5
        self.alive = True
        self.is_ice = is_ice

    def update(self):
        if not self.target.alive:
            self.alive = False
            return

        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < self.speed + self.target.size:
            killed = self.target.take_damage(self.damage)
            if self.is_ice and self.target.alive:
                self.target.apply_slow(90)
            self.alive = False
            return killed
        else:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
        return False

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 4)


class Tower:
    def __init__(self, grid_x, grid_y, tower_type):
        config = TOWER_TYPES[tower_type]
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE + GRID_SIZE // 2
        self.y = grid_y * GRID_SIZE + GRID_SIZE // 2
        self.type = tower_type
        self.name = config["name"]
        self.damage = config["damage"]
        self.range = config["range"]
        self.fire_rate = config["fire_rate"]
        self.color = config["color"]
        self.cost = config["cost"]
        self.level = 1
        self.max_level = config["max_level"]
        self.upgrade_cost = config["upgrade_cost"]
        self.upgrade_damage = config["upgrade_damage"]
        self.fire_timer = 0
        self.target = None
        self.bullets = []
        self.selected = False

    def get_upgrade_cost(self):
        if self.level >= self.max_level:
            return None
        return self.upgrade_cost * self.level

    def upgrade(self):
        if self.level >= self.max_level:
            return False
        self.level += 1
        self.damage += self.upgrade_damage
        self.range += 10
        self.fire_rate = max(15, self.fire_rate - 5)
        return True

    def find_target(self, enemies):
        closest = None
        min_dist = self.range
        for enemy in enemies:
            if not enemy.alive:
                continue
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < min_dist:
                min_dist = dist
                closest = enemy
        self.target = closest

    def update(self, enemies):
        self.fire_timer += 1
        killed_count = 0
        gold_earned = 0

        # 更新子弹
        for bullet in self.bullets[:]:
            result = bullet.update()
            if result:
                killed_count += 1
                gold_earned += bullet.target.reward
            if not bullet.alive:
                self.bullets.remove(bullet)

        # 寻找目标并射击
        self.find_target(enemies)
        if self.target and self.fire_timer >= self.fire_rate:
            self.fire_timer = 0
            is_ice = self.type == "ice"
            bullet = Bullet(self.x, self.y, self.target, self.damage, self.color, is_ice)
            self.bullets.append(bullet)

        return killed_count, gold_earned

    def draw(self, screen):
        # 选中时显示范围
        if self.selected:
            range_surface = pygame.Surface((self.range * 2, self.range * 2), pygame.SRCALPHA)
            pygame.draw.circle(range_surface, (255, 255, 255, 40), (self.range, self.range), self.range)
            pygame.draw.circle(range_surface, (255, 255, 255, 100), (self.range, self.range), self.range, 2)
            screen.blit(range_surface, (self.x - self.range, self.y - self.range))

        # 塔基座
        base_rect = pygame.Rect(
            self.x - GRID_SIZE // 2 + 4,
            self.y - GRID_SIZE // 2 + 4,
            GRID_SIZE - 8,
            GRID_SIZE - 8
        )
        pygame.draw.rect(screen, self.color, base_rect)
        pygame.draw.rect(screen, BLACK, base_rect, 2)

        # 等级标记
        if self.level > 1:
            for i in range(self.level - 1):
                star_x = self.x - 6 + i * 8
                star_y = self.y - GRID_SIZE // 2 + 2
                pygame.draw.circle(screen, YELLOW, (star_x, star_y), 3)

        # 炮管方向指示
        if self.target and self.target.alive:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 0:
                end_x = self.x + (dx / dist) * 18
                end_y = self.y + (dy / dist) * 18
                pygame.draw.line(screen, BLACK, (self.x, self.y), (int(end_x), int(end_y)), 3)

        # 子弹
        for bullet in self.bullets:
            bullet.draw(screen)

    def get_sell_price(self):
        total = self.cost
        for i in range(1, self.level):
            total += self.upgrade_cost * i
        return total // 2
