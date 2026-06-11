from app.game.model.tiles import Tile

# 嶺上牌1枚を表すラッパークラス
class RinshanState:
    def __init__(self, tile):
        self.tile:Tile = tile
        self.is_tumo = False  


class RinshanTiles:
    def __init__(self):
        self.states = list[RinshanState]()

    def add_tile(self, tile: Tile):
        self.states.append(RinshanState(tile))
    
    # 嶺上牌をツモるメソッド
    def draw_tile(self) -> Tile:
        for state in self.states:
            if not state.is_tumo:
                state.is_tumo = True
                return state.tile
        return None  # ツモれる嶺上牌がない場合は None を返す
