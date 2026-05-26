from database import (
    create_player, get_player, update_player_gold,
    unlock_next_level, update_high_score,
    update_endless_best_wave, update_level_score, get_level_scores
)


class Player:
    def __init__(self, name="Player1"):
        self.player_id = create_player(name)
        self.name = name
        self.load_data()

    def load_data(self):
        data = get_player(self.player_id)
        self.gold = data["gold"]
        self.unlocked_level = data["unlocked_level"]
        self.high_score = data["high_score"]
        self.endless_best_wave = data["endless_best_wave"]

    def add_gold(self, amount):
        self.gold += amount
        update_player_gold(self.player_id, self.gold)

    def spend_gold(self, amount):
        if self.gold >= amount:
            self.gold -= amount
            update_player_gold(self.player_id, self.gold)
            return True
        return False

    def unlock_level(self, level):
        if level > self.unlocked_level:
            self.unlocked_level = level
            unlock_next_level(self.player_id, level)

    def set_high_score(self, score):
        if score > self.high_score:
            self.high_score = score
            update_high_score(self.player_id, score)

    def set_endless_best_wave(self, wave):
        if wave > self.endless_best_wave:
            self.endless_best_wave = wave
            update_endless_best_wave(self.player_id, wave)

    def save_level_score(self, level_number, score, stars):
        update_level_score(self.player_id, level_number, score, stars)

    def get_all_level_scores(self):
        return get_level_scores(self.player_id)
