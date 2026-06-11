from app.game.model.tiles import Tile

class Discard:
    def __init__(self, tile: Tile, is_riichi: bool=False):

        self.tile = tile
        self.is_meld = False
        self.is_riichi = is_riichi

    def __repr__(self):
        return f"{self.tile}"
