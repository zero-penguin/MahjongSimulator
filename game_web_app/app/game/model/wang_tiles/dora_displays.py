from app.game.model.tiles import Tile

# 通常ドラ表示クラス
class NomalDoraDisplay:
    def __init__(self):
        self.tile: Tile = None  # ドラ表示牌のTileオブジェクト  
        self.is_open = False  # ドラ表示牌が公開されているかどうかのフラグ

# 裏ドラ表示クラス
class UraDoraDisplay:
    def __init__(self):
        self.tile: Tile = None      # 裏ドラ表示牌のTileオブジェクト
        self.is_open = False  # 裏ドラ表示牌が公開されているかどうかのフラグ

