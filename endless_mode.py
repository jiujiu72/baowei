from settings import *
from level import grid_to_pixel, get_path_cells, grid_path_to_pixel

ENDLESS_GRID_PATH = [
    (0, 7), (4, 7), (4, 2), (10, 2),
    (10, 12), (16, 12), (16, 4), (20, 4),
    (20, 9), (23, 9)
]

ENDLESS_CARROT_GRID = (23, 9)


def get_endless_wave(wave_number):
    hp_mult = 1.0 + (wave_number - 1) * 0.3
    speed_mult = 1.0 + (wave_number - 1) * 0.05
    base_count = 5 + wave_number * 2

    enemies = []

    normal_count = max(3, base_count - wave_number)
    enemies.append(("normal", normal_count, hp_mult, speed_mult))

    if wave_number >= 2:
        fast_count = min(wave_number * 2, 20)
        enemies.append(("fast", fast_count, hp_mult, speed_mult))

    if wave_number >= 4:
        tank_count = min(wave_number - 2, 12)
        enemies.append(("tank", tank_count, hp_mult, speed_mult))

    if wave_number % 5 == 0:
        boss_count = wave_number // 5
        enemies.append(("boss", boss_count, hp_mult * 1.5, speed_mult * 0.8))

    delay = max(10, 35 - wave_number)
    gold_bonus = wave_number * 30

    return {
        "enemies": enemies,
        "delay": delay,
        "gold_bonus": gold_bonus,
        "hp_multiplier": hp_mult,
        "speed_multiplier": speed_mult
    }


def get_endless_path():
    return grid_path_to_pixel(ENDLESS_GRID_PATH)


def get_endless_carrot_pos():
    return grid_to_pixel(*ENDLESS_CARROT_GRID)


def get_endless_blocked_cells():
    cells = set(get_path_cells(ENDLESS_GRID_PATH))
    cells.add(ENDLESS_CARROT_GRID)
    return cells
