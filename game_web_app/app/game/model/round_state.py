from app.game.model.tiles import Tile

class RoundState:
    def __init__(self, winds: list[Tile]):
        self.winds = winds
        self.round_number = 1
        self.honba = 0
        self.dealer_id = 1
    
    def round_wind(self):
        if len(self.winds)>0:
            return self.winds[self.round_number-1].tile_id
        return ""

    def __repr__(self):
        if len(self.winds)>0:
            return f"{self.winds[self.round_number-1].tile_name} {self.round_number}局 本場{self.honba} 親{self.dealer_id}"
        return ""
    
    def to_dict(self):
        return {
            "round_wind": self.round_wind(),
            "round_number": self.round_number,
            "honba": self.honba,
            "dealer_id": self.dealer_id
        }
