from settings import *


def grid_to_pixel(gx, gy):
    return (gx * GRID_SIZE + GRID_SIZE // 2, gy * GRID_SIZE + GRID_SIZE // 2)


def get_path_cells(grid_path):
    cells = []
    for i in range(len(grid_path) - 1):
        x1, y1 = grid_path[i]
        x2, y2 = grid_path[i + 1]
        if x1 == x2:
            step = 1 if y2 > y1 else -1
            for y in range(y1, y2 + step, step):
                if (x1, y) not in cells:
                    cells.append((x1, y))
        elif y1 == y2:
            step = 1 if x2 > x1 else -1
            for x in range(x1, x2 + step, step):
                if (x, y1) not in cells:
                    cells.append((x, y1))
    return cells


def grid_path_to_pixel(grid_path):
    cells = get_path_cells(grid_path)
    return [grid_to_pixel(gx, gy) for gx, gy in cells]


# Paths defined as grid coordinates (col, row)
# Play area: 24 cols (0-23) x 14 rows (0-13), bottom 60px reserved for UI
LEVELS = {
    1: {
        "name": "Grassland",
        "grid_path": [
            (0, 7), (3, 7), (3, 3), (9, 3),
            (9, 11), (15, 11), (15, 7), (23, 7)
        ],
        "waves": [
            {"enemies": [("normal", 8)], "delay": 40},
            {"enemies": [("normal", 10), ("fast", 3)], "delay": 35},
            {"enemies": [("normal", 12), ("fast", 5)], "delay": 30},
            {"enemies": [("fast", 8), ("tank", 2)], "delay": 30},
            {"enemies": [("normal", 15), ("tank", 3), ("fast", 5)], "delay": 25},
        ],
        "starting_gold": 350,
        "carrot_grid": (23, 7),
    },
    2: {
        "name": "Forest",
        "grid_path": [
            (0, 2), (5, 2), (5, 7), (10, 7),
            (10, 2), (15, 2), (15, 12), (20, 12),
            (20, 7), (23, 7)
        ],
        "waves": [
            {"enemies": [("normal", 10), ("fast", 5)], "delay": 35},
            {"enemies": [("fast", 10), ("tank", 3)], "delay": 30},
            {"enemies": [("normal", 15), ("fast", 8), ("tank", 5)], "delay": 25},
            {"enemies": [("tank", 8), ("fast", 10)], "delay": 25},
            {"enemies": [("normal", 20), ("fast", 10), ("tank", 5), ("boss", 1)], "delay": 20},
        ],
        "starting_gold": 400,
        "carrot_grid": (23, 7),
    },
    3: {
        "name": "Volcano",
        "grid_path": [
            (0, 13), (4, 13), (4, 1), (12, 1),
            (12, 9), (8, 9), (8, 13), (16, 13),
            (16, 5), (20, 5), (20, 11), (23, 11)
        ],
        "waves": [
            {"enemies": [("normal", 12), ("fast", 8)], "delay": 30},
            {"enemies": [("fast", 15), ("tank", 5)], "delay": 25},
            {"enemies": [("tank", 8), ("fast", 12), ("normal", 10)], "delay": 22},
            {"enemies": [("normal", 20), ("tank", 8), ("boss", 1)], "delay": 20},
            {"enemies": [("fast", 20), ("tank", 10), ("boss", 2)], "delay": 18},
            {"enemies": [("normal", 25), ("fast", 15), ("tank", 10), ("boss", 3)], "delay": 15},
        ],
        "starting_gold": 450,
        "carrot_grid": (23, 11),
    }
}

TOTAL_LEVELS = len(LEVELS)


def get_level_data(level_number):
    level = LEVELS[level_number]
    pixel_path = grid_path_to_pixel(level["grid_path"])
    carrot_pos = grid_to_pixel(*level["carrot_grid"])
    return {
        "name": level["name"],
        "path": pixel_path,
        "waves": level["waves"],
        "starting_gold": level["starting_gold"],
        "carrot_pos": carrot_pos,
    }


def get_blocked_cells(level_number):
    level = LEVELS[level_number]
    cells = set(get_path_cells(level["grid_path"]))
    cells.add(level["carrot_grid"])
    return cells
