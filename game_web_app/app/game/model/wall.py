import random
import copy
from app.game.model.jongs import Jong
from app.game.model.tiles import Tile  # 既存 Tile クラスを使用
from app.game.model.wang_tiles.wang_tile import WangTile
from app.game.model.wang_tiles.kandora_diplays import KanDoraDisplay,UraKanDoraDisplay

class Wall:
    def __init__(self, tiles:list[Tile]=None):
        """
        tiles: Tile オブジェクトのリスト
        """
        self.tiles = tiles
        self.wang_tiles_count = 14
        self.wall_tiles:list[Tile]=None #山牌
        self.wang_tile:WangTile=None #王牌

    def shuffle(self):
        random.shuffle(self.tiles)

    def separate(self, kaimon:int):
        """開門場所からスライスして並べ直し、王牌を分ける"""
        kaimon = kaimon * 2 #2段重ねになっているのを想定
        tiles = self.tiles[kaimon-1:len(self.tiles)]
        tiles.extend(self.tiles[0:kaimon])
        # 山牌
        self.wall_tiles = tiles[0:len(tiles)-self.wang_tiles_count]
        # 王牌
        wang_tile = WangTile()
        wang_tile.tile = tiles[len(tiles)-self.wang_tiles_count-1:len(tiles)]
        # 嶺上牌(王牌の後ろから4つ)
        for position in [2,1,4,3]:
            idx = self.wang_tiles_count - position
            wang_tile.rinshan_tile.add_tile(wang_tile.tile[idx])
        # ドラ表示牌
        wang_tile.dora_display_indicator.tile = wang_tile.tile[self.wang_tiles_count-6]
        wang_tile.dora_display_indicator.is_open = True
        # 裏ドラ表示牌
        wang_tile.ura_dora_display_indicator.tile = wang_tile.tile[self.wang_tiles_count-5]
        wang_tile.ura_dora_display_indicator.is_open = False # リーチ和了りしたときにopenする
        # 槓ドラ(新ドラ)表示牌仕込み
        for position in [8,10,12,14]:
            idx = self.wang_tiles_count - position
            dradisp = KanDoraDisplay()
            dradisp.tile = wang_tile.tile[idx]
            wang_tile.kandora_display_indicator.append(dradisp)
        # 裏槓ドラ表示牌仕込み
        for position in [7,9,11,13]:
            idx = self.wang_tiles_count - position
            dradisp = UraKanDoraDisplay()
            dradisp.tile = wang_tile.tile[idx]
            wang_tile.ura_kandora_display_indicator.append(dradisp)
        self.wang_tile = wang_tile

    def draw_tile(self) -> Tile:
        """山から1枚引く"""
        if not self.wall_tiles:
            return None
        return self.wall_tiles.pop(0)

    def __repr__(self):
        return f"Wall: 残り牌数 {len(self.wall_tiles)}"

    @staticmethod
    def create_wall(jong:Jong) -> Wall:
        """ 山牌用の牌情報取得 """

        maptiles = jong.use_tiles
        tiles = list[Tile]()

        # print(f"use_tile({len(maptiles)})={maptiles}")

        for maptile in maptiles:
            for i in range(0, maptile.set_amount):
                tile = copy.deepcopy(maptile)
                tile.red = False
                if(i==0 and maptile.red):
                    tile.red = True
                tiles.append(tile)
        
        # print(f"walls({len(tiles)})={tiles}")

        wall = Wall()
        wall.wang_tiles_count = jong.wang_tiles_count
        wall.tiles = tiles
        wall.shuffle()
        #index付与
        index = -1
        for tile in wall.tiles:
            index += 1
            tile.index = index + 0
        wall.separate(random.randrange(start=2,stop=12)) #開門

        return wall
