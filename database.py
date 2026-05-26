import sqlite3
from settings import DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            gold INTEGER DEFAULT 0,
            unlocked_level INTEGER DEFAULT 1,
            high_score INTEGER DEFAULT 0,
            endless_best_wave INTEGER DEFAULT 0
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS level_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            level_number INTEGER NOT NULL,
            best_score INTEGER DEFAULT 0,
            stars INTEGER DEFAULT 0,
            FOREIGN KEY (player_id) REFERENCES players(id),
            UNIQUE(player_id, level_number)
        )
    """)
    conn.commit()
    conn.close()


def create_player(name):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO players (name) VALUES (?)", (name,))
        conn.commit()
        player_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        cursor.execute("SELECT id FROM players WHERE name = ?", (name,))
        player_id = cursor.fetchone()["id"]
    conn.close()
    return player_id


def get_player(player_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE id = ?", (player_id,))
    player = cursor.fetchone()
    conn.close()
    return player


def update_player_gold(player_id, gold):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE players SET gold = ? WHERE id = ?", (gold, player_id))
    conn.commit()
    conn.close()


def unlock_next_level(player_id, level):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE players SET unlocked_level = MAX(unlocked_level, ?) WHERE id = ?",
        (level, player_id)
    )
    conn.commit()
    conn.close()


def update_high_score(player_id, score):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE players SET high_score = MAX(high_score, ?) WHERE id = ?",
        (score, player_id)
    )
    conn.commit()
    conn.close()


def update_endless_best_wave(player_id, wave):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE players SET endless_best_wave = MAX(endless_best_wave, ?) WHERE id = ?",
        (wave, player_id)
    )
    conn.commit()
    conn.close()


def update_level_score(player_id, level_number, score, stars):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO level_scores (player_id, level_number, best_score, stars)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(player_id, level_number)
        DO UPDATE SET
            best_score = MAX(best_score, excluded.best_score),
            stars = MAX(stars, excluded.stars)
    """, (player_id, level_number, score, stars))
    conn.commit()
    conn.close()


def get_level_scores(player_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM level_scores WHERE player_id = ? ORDER BY level_number",
        (player_id,)
    )
    scores = cursor.fetchall()
    conn.close()
    return scores
