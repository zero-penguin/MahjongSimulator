from app.game.model.tiles import Tile
from app.game.model.melds import Meld
from app.game.model.discards import Discard
from app.game.model.cpu import CpuBase

class Player:
    def __init__(self):
        self.id:int = -1
        self.name:str = ""
        self.seat_wind:str = ""
        self.ai_mode = False         # AIモードフラグ
        self.points:int = 0          # 点数
        self.conceal = list[Tile]()  # 手牌(Tileのリスト)
        self.melds = list[Meld]()    # Meldのリスト
        self.discards = list[Discard]() # 捨て牌(Tileのリスト)
        self.is_riichi = False       #立直フラグ
        self.is_tsumo = False        #ツモ和了フラグ
        self.count_banmen = 0        #局中に回ってきた数
        self.is_meldsed = False      #副露フラグ
        self.exclude_pon = False     #ポン実施フラグ
        self.exclude_chi = False     #チー実施フラグ
        self.exclude_kan = False     #カン実施フラグ
        self.is_parent = False       #親判定
        self.draw_tile:Tile = None   #ツモ牌(or王牌からの補充牌)
        self.hand = list[str]()      #役のリスト(役ID)
        self.cpu: CpuBase = None     #CPU
        self.can_calls: dict[str, bool]=None #操作用。鳴き(＋リーチ、ツモ)可能かどうか
        self.meld_type: str = ""     # "ron" | "kan" | "pon" | "chi"

    def __repr__(self):
        return f"Player {self.id} ({self.seat_wind}): {self.points}点 ai:{self.ai_mode}, meld:{self.meld_type}"
    
    def to_dict(self):
        return {
            "id": self.id,
            "seat_wind": self.seat_wind,
            "points": self.points,
            "conceal": [str(t.tile_id) for t in self.conceal],
            "discards": [str(d.tile.tile_id) for d in self.discards],
            "melds": [[str(tile.tile_id) for tile in m["tiles"]] for m in self.melds] if self.melds else [],
            "is_riichi": self.is_riichi,
            "is_tsumo": self.is_tsumo,
            "count_banmen": self.count_banmen,
            "is_meldsed": self.is_meldsed,
            "exclude_pon": self.exclude_pon,
            "exclude_chi": self.exclude_chi,
            "exclude_kan": self.exclude_kan,
            "is_parent": self.is_parent,
            "meld_type": self.meld_type,
        }
