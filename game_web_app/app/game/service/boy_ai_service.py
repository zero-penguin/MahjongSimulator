from app.game.model.game_state import GameState
from app.game.model.tiles import Tile
from app.game.model.discards import Discard
from app.engine.judgement import Judge
import random
import copy
# TILE34_MAPを使って34インデックスに変換
from app.game.model.tiles import Tile
from app.game.model.jongs import Jong
from app.game.model.players import Player
from app.game.model.wall import Wall
from app.game.model.wang_tiles.wang_tile import WangTile
from app.game.service.shanten_service import Shanten

def ai_choose_discard_tile(player:Player, jong: Jong, wall: Wall) -> int:
    """
    AIが打牌する牌を選択する。
    ロジック：
    1. シャンテン数が変わらない牌を優先的に打牌
    2. 同じシャンテン数なら字牌や孤立牌を優先
    """
    assert not player.conceal is None, "捨て牌以前に手牌無し"
    
    # CPUの癖
    if player.cpu:
        tile = player.cpu.choice_discard(jong=jong, wall=wall, conceal=player.conceal, melds=player.melds)
        discard = Discard(tile=tile)
        player.discards.append(discard)
        print(f"cpu捨て牌={discard}")
        return discard.tile.index

    if not player.conceal:
        return None

    # player.conceal.sort(key=lambda tile: tile.tile_id)

    # best_discard_tile = None
    # shanten_num = 99
    # best_priority = -1

    # map_tile = jong.GetMapTile(conceal=player.conceal)
    # master_shuntsu = jong.GetShuntsuMaster()


    # for t in player.conceal[:]:
    #     conceal = copy.deepcopy(player.conceal)
    #     conceal.remove(t)
    #     new_shanten = Shanten(jong=jong, conceal=conceal, melds=player.melds)

    #     priority = 100
    #     # 百塔は捨てない
    #     if t.joker:
    #         priority -= 50
    #     # 孤立牌でないものを確保
    #     if t.kotsu:
    #         if map_tile[t.tile_id] > 1:
    #             priority -= 5
    #     if t.shuntsu:
    #         shuntsu = 0
    #         if t.value - 2 is master_shuntsu[t.color]:
    #             tile_id = master_shuntsu[t.color][t.value - 2]
    #             if map_tile[tile_id] > 0:
    #                 shuntsu = 1
    #         if t.value - 1 is master_shuntsu[t.color]:
    #             tile_id = master_shuntsu[t.color][t.value - 1]
    #             if map_tile[tile_id] > 0:
    #                 shuntsu = 2
    #         if t.value + 1 is master_shuntsu[t.color]:
    #             tile_id = master_shuntsu[t.color][t.value + 1]
    #             if map_tile[tile_id] > 0:
    #                 shuntsu = 2
    #         if t.value + 2 is master_shuntsu[t.color]:
    #             tile_id = master_shuntsu[t.color][t.value + 2]
    #             if map_tile[tile_id] > 0:
    #                 shuntsu = 1
    #         if shuntsu > 1:
    #             priority -= 1
        

    #     if new_shanten < shanten_num or (new_shanten == shanten_num and priority > best_priority):
    #         shanten_num = new_shanten
    #         best_discard_tile = t
    #         best_priority = priority

    # # conceal.sort(key=lambda tile: tile.tile_id)
    # return best_discard_tile

