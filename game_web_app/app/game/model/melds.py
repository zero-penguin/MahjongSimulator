from app.game.model.tiles import Tile

class Meld:
    def __init__(self, meld_type: str ="", meld_branch: str="", tiles: list[Tile]=None, from_player_id: int=0, meld_tile_id: str=""):
        """
        meld_type: 'pon', 'chi', 'kan'
        tiles: 使用した Tile のリスト
        from_player_id: 誰から鳴いたか
        """
        self.meld_type = meld_type
        self.meld_branch = meld_branch
        self.tiles = tiles
        self.from_player_id = from_player_id
        self.meld_tile_id = meld_tile_id

    def __repr__(self):
        return f"{self.meld_type}: {self.tiles} from Player {self.from_player_id}"
