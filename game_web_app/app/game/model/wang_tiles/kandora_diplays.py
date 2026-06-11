from app.game.model.tiles import Tile

# カンドラ表示クラス
class KanDoraDisplay:
    def __init__(self):
        self.tile:Tile = None # カンドラ表示牌のTileオブジェクト  
        self.is_open = False  # カンドラ表示牌が公開されているかどうかのフラグ
# 裏カンドラ表示クラス
class UraKanDoraDisplay:
    def __init__(self):
        self.tile :Tile=None  # 裏カンドラ表示牌のTileオブジェクト
        self.is_open = False  # 裏カンドラ表示牌が公開されているかどうかのフラグ
