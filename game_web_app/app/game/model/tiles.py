import copy
from app.game.db import DBClass, DB_NAME
from sqlalchemy import text

class Tile:
    def __init__(self):
        self.jong_id = ""
        self.tile_id = ""
        self.tile_name = ""
        self.sort_order = 0
        self.set_amount = 0
        self.color = ""
        self.kotsu = False
        self.shuntsu = False
        self.value = 0
        self.yaochu = False
        self.dragon = False
        self.wind = ""
        self.red = False
        self.transparent = 0
        self.joker = False
        self.attr = list[str]()
        self.dra_disp_id = ""
        # 暫定：34インデックス用
        self.mapid = -1
        # 山牌用
        self.index:int=-1

    # =========================
    # mahjong ライブラリ連携用
    # =========================

    # TILE34_MAP = {
    # "1m":0, "2m":1, "3m":2, "4m":3, "5m":4, "6m":5, "7m":6, "8m":7, "9m":8,
    # "1p":9, "2p":10, "3p":11, "4p":12, "5p":13, "6p":14, "7p":15, "8p":16, "9p":17,
    # "1s":18, "2s":19, "3s":20, "4s":21, "5s":22, "6s":23, "7s":24, "8s":25, "9s":26,
    # "1z":27, "2z":28, "3z":29, "4z":30, "5z":31, "6z":32, "7z":33,
    # # 赤ドラ
    # "0m":4,  # 赤五萬 → 5mの34インデックス
    # "0p":13, # 赤五筒 → 5pの34インデックス
    # "0s":22, # 赤五索 → 5sの34インデックス
    # }


    def to_mahjong_index(self):
        # return Tile.TILE34_MAP[self.tile_id]
        return self.mapid

    def __repr__(self):
        return f"<Tile {self.tile_name} ({self.jong_id}-{self.tile_id})>"

    @staticmethod
    def GetMapTiles(jong_id: str) -> dict[str, int]:
        """ 向聴数取得用 """
        
        sql = f"SELECT t.tile_id FROM tiles t WHERE t.jong_id = :jong_id AND t.status = :status ORDER BY t.sort_order ASC"
        paramdic = dict[str, str]()
        paramdic["jong_id"] = jong_id
        paramdic["status"] = "0"
        dbc = DBClass(DB_NAME)

        result = dict[str, int]()

        with dbc.engine.begin() as Connection:
            reader = Connection.execute(text(sql), paramdic)

            idx = -1
            for row in reader:
                idx = idx + 1
                result[row.tile_id] = idx

        return result

    @staticmethod
    def GetTileInfos(jong_id: str) -> list[Tile]:
        """ 牌情報取得用 """

        sql = f"SELECT t.tile_id, t.tile_name, t.sort_order, t.set_amount, t.color, t.kotsu, t.shuntsu, t.value, t.yaochu, t.dragon, t.wind, t.red, t.attr, t.dra_disp_id "
        sql += f"FROM tiles t WHERE t.jong_id = :jong_id AND t.status = :status ORDER BY t.sort_order ASC"
        paramdic = dict[str, str]()
        paramdic["jong_id"] = jong_id
        paramdic["status"] = "0"
        dbc = DBClass(DB_NAME)

        tiles = list[Tile]()

        # print(f"sql={sql}, param={paramdic}")
        with dbc.engine.begin() as Connection:
            reader = Connection.execute(text(sql), paramdic)
    
            idx = -1
            for row in reader:
                idx = idx + 1

                tile = Tile()
                tile.tile_id = row.tile_id
                tile.tile_name = row.tile_name
                tile.sort_order = row.sort_order
                tile.set_amount = int(row.set_amount or 0)
                tile.color = row.color
                tile.kotsu = row.kotsu == "1"
                tile.shuntsu = row.shuntsu == "1"
                tile.value = int(row.value or 0)
                tile.yaochu = row.yaochu == "1"
                tile.dragon = row.dragon == "1"
                tile.wind = row.wind == "1"
                tile.red = row.red == "1"
                # tile.attr
                tile.dra_disp_id = row.dra_disp_id
                tile.mapid = idx
                tiles.append(tile)

        return tiles
    
    @staticmethod
    def WindTIles(jong_id:str) -> list[Tile]:
        """ 席用 """

        sql = f"SELECT t.tile_id, t.tile_name FROM tiles t WHERE t.jong_id = :jong_id AND t.status IN (:status_normal, :status_mainte) AND t.wind = :wind ORDER BY t.sort_order ASC"
        paramdic = dict[str, str]()
        paramdic["jong_id"] = jong_id
        paramdic["status_normal"] = "0"
        paramdic["status_mainte"] = "1"
        paramdic["wind"] = "1"
        dbc = DBClass(DB_NAME)

        tiles = list[Tile]()

        with dbc.engine.begin() as Connection:
            reader = Connection.execute(text(sql), paramdic)

            for row in reader:
                tile = Tile()
                tile.tile_id = row.tile_id
                tile.tile_name = row.tile_name
                tiles.append(tile)

        return tiles
