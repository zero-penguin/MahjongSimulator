import copy
from app.game.db import DBClass, DB_NAME
from sqlalchemy import text

from app.game.model.tiles import Tile

class Jong:
    def __init__(self):
        self.jong_id = ""
        self.jong_name = ""
        self.wang_tiles_count = 14
        self.use_tiles = list[Tile]()        # 使用する牌情報
        self.map_tiles = dict[str, int]()    # MAP34用牌情報
        self.seat_winds = list[Tile]()       # 席
    
    def GetMapTile(self, conceal: list[Tile]) -> dict[str, int]:
        """雀で使用する牌をキーにした手牌の牌数"""
        # 牌マスタ 兼 手牌内の牌数
        result = dict[str, int]()
        # 初期化
        for tile in self.use_tiles:
            if not tile.joker:
                result[tile.tile_id] = 0
        # 手牌内の牌数
        for tile in conceal:
            result[tile.tile_id] += 1

        return result

    def GetShuntsuMaster(self) -> dict[str, dict[int, str]]:
        """ 順子のマスタ """
        result = dict[str, dict[int, str]]()
        for tile in self.use_tiles:
            if tile.shuntsu:
                if not tile.color is result:
                    result[tile.color] = dict[int, str]()
                result[tile.color][tile.value] = tile.tile_id

        return result

    @staticmethod
    def GetJongs() -> list[Jong]:
        """ play可能なjongs """
        
        sql = f"SELECT j.jong_id, j.jong_name FROM jongs j WHERE j.status IN (:status_normal) ORDER BY j.jong_id ASC"
        paramdic = dict[str, str]()
        paramdic["status_normal"] = "0"
        dbc = DBClass(DB_NAME)

        result = list[Jong]()

        with dbc.engine.begin() as Connection:
            reader = Connection.execute(text(sql), paramdic)

            for row in reader:
                jong = Jong()
                jong.jong_id = row.jong_id
                jong.jong_name = row.jong_name
                result.append(jong)

        return result

    @staticmethod
    def GetJong(jong_id: str) -> Jong:
        """ jong情報取得 """
        
        sql = f"SELECT j.jong_id, j.jong_name FROM jongs j WHERE j.jong_id = :jong_id AND j.status = :status ORDER BY j.jong_id ASC"
        paramdic = dict[str, str]()
        paramdic["jong_id"] = jong_id
        paramdic["status"] = "0"
        dbc = DBClass(DB_NAME)

        with dbc.engine.begin() as Connection:
            reader = Connection.execute(text(sql), paramdic)

            for row in reader:
                result = Jong()
                result.jong_id = row.jong_id
                result.jong_name = row.jong_name
                result.use_tiles = Tile.GetTileInfos(jong_id=row.jong_id)
                result.map_tiles = Tile.GetMapTiles(jong_id=row.jong_id)
                result.seat_winds = Tile.WindTIles(jong_id=row.jong_id)
                return result
        
        return None
