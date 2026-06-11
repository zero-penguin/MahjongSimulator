from app.game.model.game_state import GameState
from app.game.model.tiles import Tile
from app.game.model.wall import Wall
from app.game.model.wang_tiles.kandora_diplays import KanDoraDisplay,UraKanDoraDisplay
# ---------------------------------------
# ワン牌からドラ表示牌までをサポートするライブラリ
# ---------------------------------------

# カンドラ表示牌決定関数
def kan_dora_display_phase(game_state:GameState):
    
    # ワン牌クラスを外部参照
    wang_tiles = game_state.wall.wang_tile

    # カンドラ表示牌をドラクラスのtile属性にセット
    sindra:Tile = None
    for kandra in wang_tiles.kandora_display_indicator:
        if not kandra.is_open and sindra is None:
            sindra = kandra
            kandra.is_open = True
            break

    print("カンドラ表示牌:", sindra)

# 裏カンドラ表示牌決定関数
def ura_kan_dora_display_phase(game_state:GameState):
    
    # ワン牌クラスを外部参照
    wang_tiles = game_state.wall.wang_tile

    # 裏カンドラ表示牌をドラクラスのtile属性にセット
    ura_sindra:Tile = None
    for ura_kandra in wang_tiles.ura_kandora_display_indicator:
        if not ura_kandra.is_open and ura_sindra is None:
            ura_sindra = ura_kandra
            # ura_kandra.is_open = True # リーチ和了りしたときにopenする
            break

    print("裏カンドラ表示牌:", ura_sindra)
