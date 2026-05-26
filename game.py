import pygame
import sys
import math
from settings import *
from player import Player
from tower import Tower
from enemy import Enemy
from level import get_level_data, get_blocked_cells, TOTAL_LEVELS
from endless_mode import get_endless_wave, get_endless_path, get_endless_carrot_pos, get_endless_blocked_cells


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.font_large = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 20)
        self.player = Player("Player1")
        self.state = STATE_MENU
        self.running = True

        # 游戏数据
        self.current_level = 0
        self.is_endless = False
        self.towers = []
        self.enemies = []
        self.path = []
        self.carrot_pos = (0, 0)
        self.carrot_hp = CARROT_HP
        self.gold = STARTING_GOLD
        self.score = 0
        self.wave_number = 0
        self.total_waves = 0
        self.spawn_queue = []
        self.spawn_timer = 0
        self.spawn_delay = 30
        self.wave_in_progress = False
        self.all_waves_done = False
        self.blocked_cells = set()
        self.tower_cells = set()

        # UI状态
        self.selected_tower_type = None
        self.selected_tower = None
        self.show_tower_menu = False
        self.hover_grid = None

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_click(event.pos, event.button)
            elif event.type == pygame.MOUSEMOTION:
                if self.state in (STATE_PLAYING, STATE_ENDLESS):
                    gx = event.pos[0] // GRID_SIZE
                    gy = event.pos[1] // GRID_SIZE
                    self.hover_grid = (gx, gy)
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.state in (STATE_PLAYING, STATE_ENDLESS):
                self.state = STATE_LEVEL_SELECT
            elif self.state == STATE_LEVEL_SELECT:
                self.state = STATE_MENU
            elif self.state in (STATE_GAME_OVER, STATE_VICTORY):
                self.state = STATE_LEVEL_SELECT
        elif key == pygame.K_SPACE:
            if self.state in (STATE_PLAYING, STATE_ENDLESS):
                if not self.wave_in_progress and not self.all_waves_done:
                    self.start_next_wave()
        elif key == pygame.K_1:
            self.selected_tower_type = "cannon"
            self.selected_tower = None
        elif key == pygame.K_2:
            self.selected_tower_type = "arrow"
            self.selected_tower = None
        elif key == pygame.K_3:
            self.selected_tower_type = "magic"
            self.selected_tower = None
        elif key == pygame.K_4:
            self.selected_tower_type = "ice"
            self.selected_tower = None

    def handle_click(self, pos, button):
        if self.state == STATE_MENU:
            self.handle_menu_click(pos)
        elif self.state == STATE_LEVEL_SELECT:
            self.handle_level_select_click(pos)
        elif self.state in (STATE_PLAYING, STATE_ENDLESS):
            self.handle_game_click(pos, button)
        elif self.state in (STATE_GAME_OVER, STATE_VICTORY):
            self.state = STATE_LEVEL_SELECT

    def handle_menu_click(self, pos):
        x, y = pos
        # 开始游戏按钮
        if 380 <= x <= 580 and 300 <= y <= 360:
            self.state = STATE_LEVEL_SELECT
        # 退出按钮
        elif 380 <= x <= 580 and 400 <= y <= 460:
            self.running = False

    def handle_level_select_click(self, pos):
        x, y = pos
        # 关卡按钮
        for i in range(TOTAL_LEVELS):
            bx = 150 + i * 250
            by = 250
            if bx <= x <= bx + 180 and by <= y <= by + 180:
                if i + 1 <= self.player.unlocked_level:
                    self.start_level(i + 1)
                return

        # 无尽模式按钮
        if 350 <= x <= 610 and 500 <= y <= 560:
            self.start_endless()

    def handle_game_click(self, pos, button):
        x, y = pos
        gx = x // GRID_SIZE
        gy = y // GRID_SIZE

        # 右键取消选择
        if button == 3:
            self.selected_tower_type = None
            self.selected_tower = None
            return

        # 点击底部面板的炮塔选择
        if y >= SCREEN_HEIGHT - 60:
            tower_types = list(TOWER_TYPES.keys())
            for i, tt in enumerate(tower_types):
                btn_x = 20 + i * 160
                if btn_x <= x <= btn_x + 140:
                    self.selected_tower_type = tt
                    self.selected_tower = None
                    return
            # 开始波次按钮
            if 700 <= x <= 860:
                if not self.wave_in_progress and not self.all_waves_done:
                    self.start_next_wave()
            return

        # 点击已有炮塔
        for tower in self.towers:
            if tower.grid_x == gx and tower.grid_y == gy:
                self.selected_tower = tower
                self.selected_tower_type = None
                tower.selected = True
                for t in self.towers:
                    if t != tower:
                        t.selected = False
                return

        # 放置炮塔
        if self.selected_tower_type:
            if self.can_build(gx, gy):
                cost = TOWER_TYPES[self.selected_tower_type]["cost"]
                if self.gold >= cost:
                    self.gold -= cost
                    tower = Tower(gx, gy, self.selected_tower_type)
                    self.towers.append(tower)
                    self.tower_cells.add((gx, gy))
                    self.selected_tower_type = None
            return

        # 升级/出售已选中炮塔
        if self.selected_tower:
            # 升级按钮区域（在塔的上方）
            tx = self.selected_tower.x
            ty = self.selected_tower.y - 50
            if abs(x - tx) < 40 and abs(y - ty) < 15:
                upgrade_cost = self.selected_tower.get_upgrade_cost()
                if upgrade_cost and self.gold >= upgrade_cost:
                    self.gold -= upgrade_cost
                    self.selected_tower.upgrade()
                return
            # 出售按钮
            if abs(x - tx) < 40 and abs(y - (ty + 30)) < 15:
                sell_price = self.selected_tower.get_sell_price()
                self.gold += sell_price
                self.tower_cells.discard((self.selected_tower.grid_x, self.selected_tower.grid_y))
                self.towers.remove(self.selected_tower)
                self.selected_tower = None
                return

        # 取消选择
        self.selected_tower = None
        for t in self.towers:
            t.selected = False

    def can_build(self, gx, gy):
        if gx < 0 or gx >= GRID_COLS or gy < 0 or gy >= (SCREEN_HEIGHT - 60) // GRID_SIZE:
            return False
        if (gx, gy) in self.blocked_cells:
            return False
        if (gx, gy) in self.tower_cells:
            return False
        return True

    def start_level(self, level_number):
        self.current_level = level_number
        self.is_endless = False
        level_data = get_level_data(level_number)
        self.path = level_data["path"]
        self.carrot_pos = level_data["carrot_pos"]
        self.gold = level_data["starting_gold"]
        self.total_waves = len(level_data["waves"])
        self.reset_game_state()
        self.blocked_cells = get_blocked_cells(level_number)
        self.state = STATE_PLAYING

    def start_endless(self):
        self.is_endless = True
        self.current_level = 0
        self.path = get_endless_path()
        self.carrot_pos = get_endless_carrot_pos()
        self.gold = 400
        self.total_waves = 999
        self.reset_game_state()
        self.blocked_cells = get_endless_blocked_cells()
        self.state = STATE_ENDLESS

    def reset_game_state(self):
        self.towers = []
        self.enemies = []
        self.tower_cells = set()
        self.carrot_hp = CARROT_HP
        self.score = 0
        self.wave_number = 0
        self.spawn_queue = []
        self.spawn_timer = 0
        self.wave_in_progress = False
        self.all_waves_done = False
        self.selected_tower_type = None
        self.selected_tower = None

    def start_next_wave(self):
        self.wave_number += 1

        if self.is_endless:
            wave_data = get_endless_wave(self.wave_number)
            self.spawn_delay = wave_data["delay"]
            self.gold += wave_data["gold_bonus"]
            for enemy_type, count, hp_mult, speed_mult in wave_data["enemies"]:
                for _ in range(count):
                    self.spawn_queue.append((enemy_type, hp_mult, speed_mult))
        else:
            level_data = get_level_data(self.current_level)
            if self.wave_number > len(level_data["waves"]):
                self.all_waves_done = True
                return
            wave = level_data["waves"][self.wave_number - 1]
            self.spawn_delay = wave["delay"]
            for enemy_type, count in wave["enemies"]:
                for _ in range(count):
                    self.spawn_queue.append((enemy_type, 1.0, 1.0))

        self.spawn_timer = 0
        self.wave_in_progress = True

    def update(self):
        if self.state not in (STATE_PLAYING, STATE_ENDLESS):
            return

        # 生成敌人
        if self.spawn_queue:
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_delay:
                self.spawn_timer = 0
                enemy_type, hp_mult, speed_mult = self.spawn_queue.pop(0)
                enemy = Enemy(enemy_type, self.path, hp_mult, speed_mult)
                self.enemies.append(enemy)

        # 更新敌人
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.reached_end:
                self.carrot_hp -= 1
                self.enemies.remove(enemy)
                if self.carrot_hp <= 0:
                    self.game_over()
                    return
            elif not enemy.alive:
                self.enemies.remove(enemy)

        # 更新炮塔
        for tower in self.towers:
            kills, gold = tower.update(self.enemies)
            self.score += kills * 100
            self.gold += gold

        # 检查波次完成
        if self.wave_in_progress and not self.spawn_queue and not self.enemies:
            self.wave_in_progress = False
            if not self.is_endless and self.wave_number >= self.total_waves:
                self.all_waves_done = True
                self.victory()

    def game_over(self):
        if self.is_endless:
            self.player.set_endless_best_wave(self.wave_number)
            self.player.set_high_score(self.score)
        else:
            self.player.save_level_score(self.current_level, self.score, 0)
        self.state = STATE_GAME_OVER

    def victory(self):
        stars = 3 if self.carrot_hp >= CARROT_HP * 0.8 else (2 if self.carrot_hp >= CARROT_HP * 0.4 else 1)
        self.player.save_level_score(self.current_level, self.score, stars)
        self.player.set_high_score(self.score)
        if self.current_level < TOTAL_LEVELS:
            self.player.unlock_level(self.current_level + 1)
        self.player.load_data()
        self.state = STATE_VICTORY

    def draw(self):
        self.screen.fill(BG_COLOR)

        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_LEVEL_SELECT:
            self.draw_level_select()
        elif self.state in (STATE_PLAYING, STATE_ENDLESS):
            self.draw_game()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
        elif self.state == STATE_VICTORY:
            self.draw_victory()

        pygame.display.flip()

    def draw_menu(self):
        self.screen.fill((40, 60, 80))

        # 标题
        title = self.font_large.render("CARROT DEFENSE", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))

        subtitle = self.font.render("Tower Defense Game", True, LIGHT_GRAY)
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 210))

        # 开始按钮
        pygame.draw.rect(self.screen, GREEN, (380, 300, 200, 60), border_radius=10)
        start_text = self.font.render("START", True, WHITE)
        self.screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, 318))

        # 退出按钮
        pygame.draw.rect(self.screen, RED, (380, 400, 200, 60), border_radius=10)
        quit_text = self.font.render("QUIT", True, WHITE)
        self.screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 418))

        # 玩家信息
        info = self.font_small.render(
            f"High Score: {self.player.high_score}  Best Wave: {self.player.endless_best_wave}",
            True, LIGHT_GRAY
        )
        self.screen.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, 550))

    def draw_level_select(self):
        self.screen.fill((30, 50, 70))

        title = self.font_large.render("SELECT LEVEL", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        # 绘制关卡按钮
        for i in range(TOTAL_LEVELS):
            bx = 150 + i * 250
            by = 250
            unlocked = i + 1 <= self.player.unlocked_level
            color = GREEN if unlocked else GRAY
            pygame.draw.rect(self.screen, color, (bx, by, 180, 180), border_radius=15)
            pygame.draw.rect(self.screen, WHITE, (bx, by, 180, 180), 3, border_radius=15)

            # 关卡名
            from level import LEVELS
            level_name = LEVELS[i + 1]["name"]
            name_text = self.font.render(level_name, True, WHITE)
            self.screen.blit(name_text, (bx + 90 - name_text.get_width() // 2, by + 50))

            # 关卡号
            num_text = self.font_large.render(str(i + 1), True, WHITE)
            self.screen.blit(num_text, (bx + 90 - num_text.get_width() // 2, by + 90))

            if not unlocked:
                lock_text = self.font.render("LOCKED", True, WHITE)
                self.screen.blit(lock_text, (bx + 80, by + 140))

        # 无尽模式按钮
        pygame.draw.rect(self.screen, PURPLE, (350, 500, 260, 60), border_radius=10)
        pygame.draw.rect(self.screen, WHITE, (350, 500, 260, 60), 2, border_radius=10)
        endless_text = self.font.render("ENDLESS MODE", True, WHITE)
        self.screen.blit(endless_text, (SCREEN_WIDTH // 2 - endless_text.get_width() // 2, 515))

        best_wave = self.font_small.render(f"Best Wave: {self.player.endless_best_wave}", True, LIGHT_GRAY)
        self.screen.blit(best_wave, (SCREEN_WIDTH // 2 - best_wave.get_width() // 2, 575))

        # 返回提示
        back_text = self.font_small.render("Press ESC to go back", True, LIGHT_GRAY)
        self.screen.blit(back_text, (10, SCREEN_HEIGHT - 25))

    def draw_game(self):
        # 背景
        self.screen.fill(BG_COLOR)

        # 绘制网格
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT - 60), 1)
        for y in range(0, SCREEN_HEIGHT - 60, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y), 1)

        # 绘制路径（逐格绘制道路方块）
        for (gx, gy) in self.blocked_cells:
            road_rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, PATH_COLOR, road_rect)
            pygame.draw.rect(self.screen, BROWN, road_rect, 1)

        # 绘制不可建造区域标记（悬浮时）
        if self.hover_grid and self.selected_tower_type:
            gx, gy = self.hover_grid
            color = (0, 255, 0, 80) if self.can_build(gx, gy) else (255, 0, 0, 80)
            s = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            s.fill(color)
            self.screen.blit(s, (gx * GRID_SIZE, gy * GRID_SIZE))

        # 绘制萝卜
        cx, cy = self.carrot_pos
        pygame.draw.circle(self.screen, ORANGE, (cx, cy), 20)
        pygame.draw.circle(self.screen, GREEN, (cx, cy - 18), 8)
        # 萝卜血量
        hp_text = self.font_small.render(f"{self.carrot_hp}/{CARROT_HP}", True, WHITE)
        self.screen.blit(hp_text, (cx - hp_text.get_width() // 2, cy + 25))

        # 绘制炮塔
        for tower in self.towers:
            tower.draw(self.screen)

        # 绘制敌人
        for enemy in self.enemies:
            enemy.draw(self.screen)

        # 选中炮塔信息
        if self.selected_tower:
            self.draw_tower_info()

        # 底部面板
        self.draw_bottom_panel()

        # 顶部信息
        self.draw_top_hud()

    def draw_tower_info(self):
        tower = self.selected_tower
        tx = tower.x
        ty = tower.y - 55

        # 升级按钮
        upgrade_cost = tower.get_upgrade_cost()
        if upgrade_cost:
            color = YELLOW if self.gold >= upgrade_cost else GRAY
            pygame.draw.rect(self.screen, color, (tx - 40, ty - 5, 80, 20), border_radius=3)
            text = self.font_small.render(f"Upgrade ${upgrade_cost}", True, BLACK)
            self.screen.blit(text, (tx - text.get_width() // 2, ty - 2))
        else:
            pygame.draw.rect(self.screen, GRAY, (tx - 40, ty - 5, 80, 20), border_radius=3)
            text = self.font_small.render("MAX LV", True, BLACK)
            self.screen.blit(text, (tx - text.get_width() // 2, ty - 2))

        # 出售按钮
        sell_price = tower.get_sell_price()
        pygame.draw.rect(self.screen, RED, (tx - 40, ty + 20, 80, 20), border_radius=3)
        sell_text = self.font_small.render(f"Sell ${sell_price}", True, WHITE)
        self.screen.blit(sell_text, (tx - sell_text.get_width() // 2, ty + 23))

    def draw_bottom_panel(self):
        # 面板背景
        panel_rect = pygame.Rect(0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60)
        pygame.draw.rect(self.screen, (30, 30, 50), panel_rect)
        pygame.draw.line(self.screen, WHITE, (0, SCREEN_HEIGHT - 60), (SCREEN_WIDTH, SCREEN_HEIGHT - 60), 2)

        # 炮塔选择按钮
        tower_types = list(TOWER_TYPES.keys())
        for i, tt in enumerate(tower_types):
            config = TOWER_TYPES[tt]
            btn_x = 20 + i * 160
            btn_y = SCREEN_HEIGHT - 50
            is_selected = self.selected_tower_type == tt
            can_afford = self.gold >= config["cost"]

            border_color = YELLOW if is_selected else (WHITE if can_afford else GRAY)
            bg_color = config["color"] if can_afford else DARK_GRAY
            pygame.draw.rect(self.screen, bg_color, (btn_x, btn_y, 140, 40), border_radius=5)
            pygame.draw.rect(self.screen, border_color, (btn_x, btn_y, 140, 40), 2, border_radius=5)

            text = self.font_small.render(f"{config['name']} ${config['cost']}", True, WHITE)
            self.screen.blit(text, (btn_x + 10, btn_y + 12))

        # 下一波按钮
        if not self.wave_in_progress and not self.all_waves_done:
            pygame.draw.rect(self.screen, ORANGE, (700, SCREEN_HEIGHT - 50, 160, 40), border_radius=5)
            wave_text = self.font.render("Next Wave [SPACE]", True, WHITE)
            self.screen.blit(wave_text, (720, SCREEN_HEIGHT - 42))

        # 快捷键提示
        tip = self.font_small.render("1-4:Tower  RClick:Cancel  ESC:Quit", True, LIGHT_GRAY)
        self.screen.blit(tip, (SCREEN_WIDTH - tip.get_width() - 10, SCREEN_HEIGHT - 15))

    def draw_top_hud(self):
        hud_bg = pygame.Surface((SCREEN_WIDTH, 35), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 150))
        self.screen.blit(hud_bg, (0, 0))

        # 金币
        gold_text = self.font.render(f"Gold: {self.gold}", True, YELLOW)
        self.screen.blit(gold_text, (10, 5))

        # 波次
        if self.is_endless:
            wave_text = self.font.render(f"Wave: {self.wave_number}  [ENDLESS]", True, WHITE)
        else:
            wave_text = self.font.render(f"Wave: {self.wave_number}/{self.total_waves}", True, WHITE)
        self.screen.blit(wave_text, (200, 5))

        # 分数
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (500, 5))

        # 生命
        hp_color = GREEN if self.carrot_hp > CARROT_HP * 0.5 else (YELLOW if self.carrot_hp > CARROT_HP * 0.25 else RED)
        hp_text = self.font.render(f"HP: {self.carrot_hp}/{CARROT_HP}", True, hp_color)
        self.screen.blit(hp_text, (700, 5))

        # 敌人数量
        enemy_text = self.font.render(f"Enemy: {len(self.enemies)}", True, RED)
        self.screen.blit(enemy_text, (870, 5))

    def draw_game_over(self):
        self.screen.fill((60, 20, 20))
        title = self.font_large.render("GAME OVER", True, RED)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))

        if self.is_endless:
            info = self.font.render(f"Reached Wave: {self.wave_number}", True, WHITE)
            best = self.font.render(f"Best Wave: {self.player.endless_best_wave}", True, YELLOW)
            self.screen.blit(best, (SCREEN_WIDTH // 2 - best.get_width() // 2, 340))
        else:
            info = self.font.render(f"Level {self.current_level} Failed", True, WHITE)
        self.screen.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, 290))

        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 390))

        tip = self.font.render("Click anywhere to continue", True, LIGHT_GRAY)
        self.screen.blit(tip, (SCREEN_WIDTH // 2 - tip.get_width() // 2, 500))

    def draw_victory(self):
        self.screen.fill((20, 50, 20))
        title = self.font_large.render("VICTORY!", True, YELLOW)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))

        info = self.font.render(f"Level {self.current_level} Complete!", True, WHITE)
        self.screen.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, 280))

        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 340))

        # 星级
        stars = 3 if self.carrot_hp >= CARROT_HP * 0.8 else (2 if self.carrot_hp >= CARROT_HP * 0.4 else 1)
        star_text = self.font_large.render("*" * stars + "." * (3 - stars), True, YELLOW)
        self.screen.blit(star_text, (SCREEN_WIDTH // 2 - star_text.get_width() // 2, 400))

        tip = self.font.render("Click anywhere to continue", True, LIGHT_GRAY)
        self.screen.blit(tip, (SCREEN_WIDTH // 2 - tip.get_width() // 2, 500))
