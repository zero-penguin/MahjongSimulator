from app.game.model.tiles import Tile
from app.game.model.wang_tiles.dora_displays import NomalDoraDisplay,UraDoraDisplay
from app.game.model.wang_tiles.rinshan_tile  import RinshanTiles
from app.game.model.wang_tiles.kandora_diplays import KanDoraDisplay,UraKanDoraDisplay

class WangTile:
    def __init__(self):
        # ワン牌のTileオブジェクト
        self.tile = list[Tile]()
        # ドラ表示牌リストをインスタンス化してクラス要素で管理
        self.dora_display_indicator = NomalDoraDisplay()
        # 裏ドラ表示牌リストをインスタンス化してクラス要素で管理
        self.ura_dora_display_indicator = UraDoraDisplay()
        # カンドラ表示牌リストをインスタンス化してクラス要素で管理
        self.kandora_display_indicator = list[KanDoraDisplay]()
        # 裏カンドラ表示牌リストをインスタンス化してクラス
        self.ura_kandora_display_indicator = list[UraKanDoraDisplay]()
        # 嶺上牌リストをインスタンス化してクラス要素で管理
        self.rinshan_tile = RinshanTiles()
    