from typing import List
from app.game.model.tiles import Tile

class TurnAction:
    """
    プレイヤーに選択させるアクション情報
    """
    def __init__(self, player_id: int):
        self.player_id = player_id
        self.can_discard: bool = False
        self.can_riichi: bool = False
        self.can_meld: bool = False
        self.can_win: bool = False
        self.options: List[Tile] = []  # 打牌候補や副露牌候補
