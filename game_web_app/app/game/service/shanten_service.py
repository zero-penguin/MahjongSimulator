import itertools
import copy
import pdb
from app.game.model.jongs import Jong
from app.game.model.tiles import Tile
from app.game.model.melds import Meld
#手牌のシャンテン数を調べるヤツの魔改造

def OneCntKotsu(temp_conceal: dict[str, int], master_kotsu: list[str]) -> int:
    """刻子があれば1を返しその刻子を抜く,そうでなければ0を返す"""
    for tile_id in master_kotsu:
        if temp_conceal[tile_id] >=3:
            temp_conceal[tile_id] -=3
            return 1
    return 0

def OneCntShunt(temp_conceal: dict[str, int], master_shuntsu: dict[str, dict[int, str]]) -> int:
    """順子があれば1を返しその刻子を抜く,そうでなければ0を返す"""
    for color in master_shuntsu:
        for value in master_shuntsu[color]:
            if not value + 2 is master_shuntsu[color]:
                continue
            tile_id1 = master_shuntsu[color][value + 0]
            tile_id2 = master_shuntsu[color][value + 1]
            tile_id3 = master_shuntsu[color][value + 2]
            if temp_conceal[tile_id1] > 0 and temp_conceal[tile_id2] > 0 and temp_conceal[tile_id3] > 0:
                temp_conceal[tile_id1] -= 1
                temp_conceal[tile_id2] -= 1
                temp_conceal[tile_id3] -= 1
                return 1
    return 0

def CntShunt(temp_conceal: dict[str, int], master_shuntsu: dict[str, dict[int, str]]) -> int:
    """順子をカウント"""
    CntS = 0
    for color in master_shuntsu:
        for value in master_shuntsu[color]:
            if not value + 2 is master_shuntsu[color]:
                continue
            tile_id1 = master_shuntsu[color][value + 0]
            tile_id2 = master_shuntsu[color][value + 1]
            tile_id3 = master_shuntsu[color][value + 2]
        
            while(temp_conceal[tile_id1] > 0 and temp_conceal[tile_id2] > 0 and temp_conceal[tile_id3] > 0):
                temp_conceal[tile_id1] -= 1
                temp_conceal[tile_id2] -= 1
                temp_conceal[tile_id3] -= 1
                CntS += 1
    return CntS              

def CntKotsu(temp_conceal: dict[str, int], master_kotsu: list[str])->int:
    """刻子をカウント"""
    CntK = 0
    for tile_id in master_kotsu:
        if temp_conceal[tile_id] >=3:
            temp_conceal[tile_id] -= 3
            CntK += 1
    return CntK

def Tartsu(temp_conceal: dict[str, int], master_shuntsu: dict[str, dict[int, str]]) -> int:
    """ターツの数を返す"""
    CntT = 0
    for color in master_shuntsu:
        for value in master_shuntsu[color]:
            if not value + 1 is master_shuntsu[color]:
                continue
            tile_id1 = master_shuntsu[color][value + 0]
            tile_id2 = master_shuntsu[color][value + 1]

            # リャンメン・ペンチャン待ち
            if temp_conceal[tile_id1] == 1 and temp_conceal[tile_id2] == 1:
                CntT +=1 
                temp_conceal[tile_id1] -= 1
                temp_conceal[tile_id2] -= 1

            if not value + 2 is master_shuntsu[color]:
                continue

            tile_id3 = master_shuntsu[color][value + 2]

            #カンチャン待ち
            if temp_conceal[tile_id1] == 1 and temp_conceal[tile_id3] == 1:
                CntT += 1
                temp_conceal[tile_id1] -= 1
                temp_conceal[tile_id3] -= 1
    return CntT

def kari_shanten(use_tiles: list[Tile], CntS: int, CntK: int, CntT: int, temp_conceal: list[Tile], melds: list[Meld]) -> int:
    """順子数と刻子数とターツ数から仮シャンテン数を返す"""
    kari_shanten = 0
    cntAtama = 0
    
    # 鳴き牌
    for meld in melds:
        if meld.meld_type == "chi":
            CntS += 1
        elif meld.meld_type == "pon":
            CntK += 1
        elif meld.meld_type == "kan":
            CntK += 1

    # 雀頭
    for tile in use_tiles:
        if temp_conceal[tile.tile_id] == 2:
            cntAtama += 1
            temp_conceal[tile.tile_id] -= 2
            CntT += 1

    Ments = CntS + CntK
    MentsTarts = Ments + CntT

    if MentsTarts >= 5:
        MentsTarts = 5
        if cntAtama == 0:MentsTarts = 4
    kari_shanten = 8 - (MentsTarts + Ments)
    # print(f"shanten-kari:{kari_shanten}:s{CntS},k{CntK},t{CntT},a{cntAtama}")
    return kari_shanten

def Shanten(jong: Jong, conceal: list[Tile], melds: list[Meld]) -> int:
    """シャンテン数を返す"""

    tilescnt = len(conceal) + len(melds)*3
    assert 12 < tilescnt or tilescnt < 15 , f"牌数合わんで({tilescnt})"

    # 刻子のマスタ
    master_kotsu = list[str]()
    # 順子のマスタ
    master_shuntsu = dict[str, dict[int, str]]()
    # 牌マスタ 兼 手牌内の牌数
    master_tile = dict[str, int]()

    # マスタ初期化
    for tile in jong.use_tiles:
        if not tile.joker:
            master_tile[tile.tile_id] = 0
        if tile.kotsu:
            master_kotsu.append(tile.tile_id)
        if tile.shuntsu:
            if not tile.color is master_shuntsu:
                master_shuntsu[tile.color] = dict[int, str]()
            master_shuntsu[tile.color][tile.value] = tile.tile_id
    
    # 手牌内の牌数
    for tile in conceal:
        master_tile[tile.tile_id] += 1
    
    # 返却予定のシャンテン数
    temp_shanten = 8
    
    # 順子→刻子の順で面子を調べる
    temp_conceal = copy.deepcopy(master_tile)
    CntK=CntS=CntT = 0
    CntS = CntShunt(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
    CntK = CntKotsu(temp_conceal=temp_conceal, master_kotsu=master_kotsu)
    CntT = Tartsu(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
    calc_shanten = kari_shanten(use_tiles=jong.use_tiles, CntS=CntS, CntK=CntK, CntT=CntT, temp_conceal=temp_conceal, melds=melds)
    if temp_shanten > calc_shanten:
        temp_shanten = calc_shanten
    
    # 刻子→順子の順で面子を調べる
    temp_conceal = copy.deepcopy(master_tile)
    CntK=CntS=CntT = 0
    CntK = CntKotsu(temp_conceal=temp_conceal, master_kotsu=master_kotsu)
    CntS = CntShunt(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
    CntT = Tartsu(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
    calc_shanten = kari_shanten(use_tiles=jong.use_tiles, CntS=CntS, CntK=CntK, CntT=CntT, temp_conceal=temp_conceal, melds=melds)
    if temp_shanten > calc_shanten:
        temp_shanten = calc_shanten

    # 一個ずつ組み合わせて計算する
    cnt = len(temp_conceal) % 3
    for pattern in itertools.permutations([0,1], cnt):
        temp_conceal = copy.deepcopy(master_tile)
        CntK=CntS=CntT = 0
        for exec in pattern:
            if exec == 0:
                CntK += OneCntKotsu(temp_conceal=temp_conceal, master_kotsu=master_kotsu)
            elif exec == 1:
                CntS += OneCntShunt(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
        CntT = Tartsu(temp_conceal=temp_conceal, master_shuntsu=master_shuntsu)
        calc_shanten = kari_shanten(use_tiles=jong.use_tiles, CntS=CntS, CntK=CntK, CntT=CntT, temp_conceal=temp_conceal, melds=melds)
        if temp_shanten > calc_shanten:
            temp_shanten = calc_shanten
    
    # 鳴いてたら作れない役
    if len(conceal) > 13:

        #国士無双のシャンテン数
        temp_conceal = copy.deepcopy(master_tile)
        kokushi = 0
        for tile in jong.use_tiles:
            if tile.yaochu:
                if temp_conceal[tile.tile_id] >=1:
                    temp_conceal[tile.tile_id] -= 1
                    kokushi += 1
        #対子がある場合はkokushiに1を足してbreakする
        for tile in jong.use_tiles:
            if tile.yaochu:
                if temp_conceal[tile.tile_id] >=1:
                    temp_conceal[tile.tile_id] -= 1
                    kokushi += 1
                    break
        calc_shanten = len(conceal) - 1 - kokushi
        if temp_shanten > calc_shanten:
            # print(f"shanten-kokusi:{calc_shanten}")
            temp_shanten = calc_shanten
        
        #n対子のシャンテン数計算
        # temp_conceal = copy.deepcopy(master_tile)
        # toits = 0
        # hai = 0
        # for tile in jong.use_tiles:
        #     if temp_conceal[tile.tile_id] >= 2:
        #         toits += 1
        #     if temp_conceal[tile.tile_id] >= 1:
        #         hai += 1
        # calc_shanten = ((len(conceal) - 1) % 2) - toits
        # if toits >= hai:
        #     calc_shanten = ((len(conceal) - 1) % 2) - toits + ((len(conceal) % 2) - hai)
        # if temp_shanten > calc_shanten:
        #     print(f"shanten-stars:{calc_shanten}")
        #     temp_shanten = calc_shanten

    return temp_shanten

