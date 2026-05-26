# 屏幕设置
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TITLE = "保卫萝卜"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 220)
YELLOW = (255, 220, 0)
ORANGE = (255, 150, 0)
PURPLE = (150, 50, 200)
GRAY = (150, 150, 150)
LIGHT_GRAY = (200, 200, 200)
DARK_GREEN = (30, 130, 30)
BROWN = (139, 90, 43)
LIGHT_BLUE = (100, 180, 255)
PINK = (255, 100, 150)
DARK_GRAY = (80, 80, 80)
BG_COLOR = (34, 139, 34)
PATH_COLOR = (194, 178, 128)
GRID_COLOR = (0, 100, 0)

# 网格设置
GRID_SIZE = 40
GRID_COLS = SCREEN_WIDTH // GRID_SIZE
GRID_ROWS = SCREEN_HEIGHT // GRID_SIZE

# 游戏状态
STATE_MENU = "menu"
STATE_LEVEL_SELECT = "level_select"
STATE_PLAYING = "playing"
STATE_ENDLESS = "endless"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"

# 炮塔类型定义
TOWER_TYPES = {
    "cannon": {
        "name": "Cannon",
        "cost": 100,
        "damage": 25,
        "range": 120,
        "fire_rate": 60,
        "color": DARK_GRAY,
        "upgrade_cost": 80,
        "upgrade_damage": 15,
        "max_level": 3
    },
    "arrow": {
        "name": "Arrow",
        "cost": 80,
        "damage": 15,
        "range": 150,
        "fire_rate": 30,
        "color": BROWN,
        "upgrade_cost": 60,
        "upgrade_damage": 10,
        "max_level": 3
    },
    "magic": {
        "name": "Magic",
        "cost": 150,
        "damage": 35,
        "range": 100,
        "fire_rate": 90,
        "color": PURPLE,
        "upgrade_cost": 100,
        "upgrade_damage": 20,
        "max_level": 3
    },
    "ice": {
        "name": "Ice",
        "cost": 120,
        "damage": 10,
        "range": 130,
        "fire_rate": 45,
        "color": LIGHT_BLUE,
        "upgrade_cost": 70,
        "upgrade_damage": 5,
        "max_level": 3
    }
}

# 敌人基础属性
ENEMY_TYPES = {
    "normal": {
        "name": "Normal",
        "hp": 100,
        "speed": 1.5,
        "reward": 20,
        "color": RED,
        "size": 12
    },
    "fast": {
        "name": "Fast",
        "hp": 60,
        "speed": 3.0,
        "reward": 25,
        "color": ORANGE,
        "size": 10
    },
    "tank": {
        "name": "Tank",
        "hp": 300,
        "speed": 0.8,
        "reward": 50,
        "color": DARK_GRAY,
        "size": 16
    },
    "boss": {
        "name": "BOSS",
        "hp": 800,
        "speed": 0.6,
        "reward": 200,
        "color": PURPLE,
        "size": 20
    }
}

# 初始金币
STARTING_GOLD = 300

# 萝卜生命值
CARROT_HP = 20

# 数据库路径
DB_PATH = "game_data.db"
