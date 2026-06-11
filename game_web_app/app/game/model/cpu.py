from app.game.model.jongs import Jong
from app.game.model.tiles import Tile
from app.game.model.melds import Meld
from mahjong.shanten import Shanten
from app.game.model.wall import Wall
from app.game.service.shanten_service import Shanten

class CpuBase:
    """CPUベース"""
    def __init__(self):
        self.id = ""
        self.name = ""
    
    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        return True

    def get_dralist(self, wall: Wall, perspective:bool = False)->list[str]:
        dralist = list[str]()
        # ドラ
        dralist.append(wall.wang_tile.dora_display_indicator.tile.tile_id)
        for kandra in wall.wang_tile.kandora_display_indicator:
            # 槓ドラ
            if perspective:
                # 透視(反則)
                if not kandra.tile.tile_id is dralist:
                    dralist.append(kandra.tile.tile_id)
            else:
                if kandra.is_open and not kandra.tile.tile_id is dralist:
                    dralist.append(kandra.tile.tile_id)
        if perspective:
            # 裏ドラ透視(反則)
            if not wall.wang_tile.ura_dora_display_indicator.tile.tile_id is dralist:
                dralist.append(wall.wang_tile.ura_dora_display_indicator.tile.tile_id)
            # 裏槓ドラ透視(反則)
            for ura_kandra in wall.wang_tile.ura_kandora_display_indicator:
                if not ura_kandra.tile.tile_id is dralist:
                    dralist.append(ura_kandra.tile.tile_id)

        return dralist

    def choice_discard(self, jong:Jong, wall: Wall, conceal:list[Tile], melds: list[Meld]) -> Tile:
        if not conceal:
            return None

        dralist = list[str]()
        # ドラ
        dralist = self.get_dralist(wall=wall)

        conceal.sort(key=lambda tile: tile.sort_order)

        best_discard_tile = None
        shanten_num = 99
        best_priority = -1

        map_tile = jong.GetMapTile(conceal=conceal)
        master_shuntsu = jong.GetShuntsuMaster()

        for t in conceal[:]:
            conceal.remove(t)
            new_shanten = Shanten(jong=jong, conceal=conceal, melds=melds)

            priority = 100
            # ドラ判定。ドラ牌として見えている牌は捨てにくくする
            if t.tile_id is dralist:
                priority -= 1
            elif t.red:
                priority -= 1
            # 百塔は捨てない
            if t.joker:
                priority -= 50
            # 字牌を優先で捨てる
            if t.dragon or t.wind:
                priority += 1
            # 孤立牌でないものを確保
            if t.kotsu:
                if map_tile[t.tile_id] > 1:
                    priority -= 5
            # if t.shuntsu:
            #     shuntsu = 0
            #     if t.value - 2 is master_shuntsu[t.color]:
            #         tile_id = master_shuntsu[t.color][t.value - 2]
            #         if map_tile[tile_id] > 0:
            #             shuntsu = 1
            #     if t.value - 1 is master_shuntsu[t.color]:
            #         tile_id = master_shuntsu[t.color][t.value - 1]
            #         if map_tile[tile_id] > 0:
            #             shuntsu = 2
            #     if t.value + 1 is master_shuntsu[t.color]:
            #         tile_id = master_shuntsu[t.color][t.value + 1]
            #         if map_tile[tile_id] > 0:
            #             shuntsu = 2
            #     if t.value + 2 is master_shuntsu[t.color]:
            #         tile_id = master_shuntsu[t.color][t.value + 2]
            #         if map_tile[tile_id] > 0:
            #             shuntsu = 1
            #     if shuntsu > 1:
            #         priority -= 1
            

            if new_shanten < shanten_num or (new_shanten == shanten_num and priority > best_priority):
                shanten_num = new_shanten
                best_discard_tile = t
                best_priority = priority

            conceal.append(t)

        conceal.sort(key=lambda tile: tile.sort_order)
        return best_discard_tile

class CpuMeld(CpuBase):
    def __init__(self):
        super().__init__()
        self.id = "meld"
        self.name = "無条件鳴き"

    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        return True
    
class CpuMenzen(CpuBase):
    def __init__(self):
        super().__init__()
        self.id = "menzen"
        self.name = "門前固執"

    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        return False

class CpuDragon(CpuBase):
    def __init__(self):
        super().__init__()
        self.id = "dragon"
        self.name = "ドラ固執"

    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        is_call = False
        
        if discard.red:
            is_call = True
        else:
            # ドラ(反則)
            dralist = self.get_dralist(wall=wall, perspective=True)
            if discard.tile_id is dralist:
                is_call = True

        return is_call

    def choice_discard(self, jong:Jong, wall: Wall,conceal:list[Tile], melds: list[Meld]) -> Tile:
        if not conceal:
            return None

        # ドラ(反則)
        dralist = self.get_dralist(wall=wall, perspective=True)

        conceal.sort(key=lambda tile: tile.sort_order)

        best_discard_tile = None
        shanten_num = 99
        best_priority = -1

        map_tile = jong.GetMapTile(conceal=conceal)
        master_shuntsu = jong.GetShuntsuMaster()

        for t in conceal[:]:
            conceal.remove(t)
            new_shanten = Shanten(jong=jong, conceal=conceal, melds=melds)

            priority = 100
            # ドラ判定。基本捨てない
            if t.tile_id is dralist:
                priority -= 50
            elif t.red:
                priority -= 50
            # ヤオ九牌を優先して捨てる
            if t.yaochu:  
                priority += 2
            # 孤立牌でないものを確保
            if t.kotsu:
                if map_tile[t.tile_id] > 1:
                    priority -= 5
            if t.shuntsu:
                shuntsu = 0
                if t.value - 2 is master_shuntsu[t.color]:
                    tile_id = master_shuntsu[t.color][t.value - 2]
                    if map_tile[tile_id] > 0:
                        shuntsu = 1
                if t.value - 1 is master_shuntsu[t.color]:
                    tile_id = master_shuntsu[t.color][t.value - 1]
                    if map_tile[tile_id] > 0:
                        shuntsu = 2
                if t.value + 1 is master_shuntsu[t.color]:
                    tile_id = master_shuntsu[t.color][t.value + 1]
                    if map_tile[tile_id] > 0:
                        shuntsu = 2
                if t.value + 2 is master_shuntsu[t.color]:
                    tile_id = master_shuntsu[t.color][t.value + 2]
                    if map_tile[tile_id] > 0:
                        shuntsu = 1
                if shuntsu > 1:
                    priority -= 1
            

            if priority > best_priority or (priority == best_priority and new_shanten < shanten_num):
                shanten_num = new_shanten
                best_discard_tile = t
                best_priority = priority

            conceal.append(t)

        conceal.sort(key=lambda tile: tile.sort_order)
        return best_discard_tile

class CpuChunchan(CpuBase):
    def __init__(self):
        super().__init__()
        self.id = "chunchan"
        self.name = "断么"

    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        return not discard.yaochu

    def choice_discard(self, jong:Jong, wall: Wall, conceal:list[Tile], melds: list[Meld]) -> Tile:
        if not conceal:
            return None

        dralist = list[str]()
        # ドラ
        dralist = self.get_dralist(wall=wall)

        conceal.sort(key=lambda tile: tile.sort_order)

        best_discard_tile = None
        shanten_num = 99
        best_priority = -1

        map_tile = jong.GetMapTile(conceal=conceal)
        master_shuntsu = jong.GetShuntsuMaster()
        master_chunchan = list[str]()
        for tile in jong.use_tiles:
            if not tile.yaochu:
                master_chunchan.append(tile.tile_id)

        for t in conceal[:]:
            conceal.remove(t)
            new_shanten = Shanten(jong=jong, conceal=conceal, melds=melds)

            priority = 100
            # ドラ判定。ドラ牌として見えている牌は捨てにくくする
            # if t.tile_id is dralist:
            #     priority -= 1
            # elif t.red:
            #     priority -= 1
            # 百塔は捨てない
            if t.joker:
                priority -= 10
            # ヤオ九牌を優先して捨てる
            if t.yaochu:
                priority += 10
            else:
                # 孤立牌でないものを確保
                if t.kotsu:
                    if map_tile[t.tile_id] > 1:
                        priority -= 5
                if t.shuntsu:
                    shuntsu = 0
                    if  t.value - 2 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value - 2]
                        if tile_id is master_chunchan:
                            if map_tile[tile_id] > 0:
                                shuntsu = 1
                    if t.value - 1 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value - 1]
                        if tile_id is master_chunchan:
                            if map_tile[tile_id] > 0:
                                shuntsu = 2
                    if t.value + 1 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value + 1]
                        if tile_id is master_chunchan:
                            if map_tile[tile_id] > 0:
                                shuntsu = 2
                    if t.value + 2 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value + 2]
                        if tile_id is master_chunchan:
                            if map_tile[tile_id] > 0:
                                shuntsu = 1
                    if shuntsu > 1:
                        priority -= 1


            if priority > best_priority or (priority == best_priority and new_shanten < shanten_num):
                shanten_num = new_shanten
                best_discard_tile = t
                best_priority = priority

            conceal.append(t)

        conceal.sort(key=lambda tile: tile.sort_order)
        return best_discard_tile

class CpuYaochu(CpuBase):
    def __init__(self):
        super().__init__()
        self.id = "yaochu"
        self.name = "么九"

    def call_meld(self, jong:Jong, wall: Wall, discard:Tile)->bool:
        return discard.yaochu

    def choice_discard(self, jong:Jong, wall: Wall, conceal:list[Tile], melds: list[Meld]) -> Tile:
        if not conceal:
            return None

        dralist = list[str]()
        # ドラ
        dralist = self.get_dralist(wall=wall)

        conceal.sort(key=lambda tile: tile.sort_order)

        best_discard_tile = None
        shanten_num = 99
        best_priority = -1

        map_tile = jong.GetMapTile(conceal=conceal)
        master_shuntsu = jong.GetShuntsuMaster()

        for t in conceal[:]:
            conceal.remove(t)
            new_shanten = Shanten(jong=jong, conceal=conceal, melds=melds)

            priority = 100
            # ドラ判定。ドラ牌として見えている牌は捨てにくくする
            # if t.tile_id is dralist:
            #     priority -= 1
            # elif t.red:
            #     priority -= 1
            # 百塔は捨てない
            if t.joker:
                priority -= 50
            # ヤオ九牌を確保
            if t.yaochu:
                priority -= 10
                # 孤立牌でないものを確保
                if t.kotsu:
                    if map_tile[t.tile_id] > 1:
                        priority -= 5
                if t.shuntsu:
                    shuntsu = 0
                    if t.value - 2 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value - 2]
                        if map_tile[tile_id] > 0:
                            shuntsu = 1
                    if t.value - 1 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value - 1]
                        if map_tile[tile_id] > 0:
                            shuntsu = 2
                    if t.value + 1 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value + 1]
                        if map_tile[tile_id] > 0:
                            shuntsu = 2
                    if t.value + 2 is master_shuntsu[t.color]:
                        tile_id = master_shuntsu[t.color][t.value + 2]
                        if map_tile[tile_id] > 0:
                            shuntsu = 1
                    if shuntsu > 1:
                        priority -= 1


            if priority > best_priority or (priority == best_priority and new_shanten < shanten_num):
                shanten_num = new_shanten
                best_discard_tile = t
                best_priority = priority

            conceal.append(t)

        conceal.sort(key=lambda tile: tile.sort_order)
        return best_discard_tile
