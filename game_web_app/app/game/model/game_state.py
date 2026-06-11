from typing import List
from app.game.model.players import Player
from app.game.model.wall import Wall
from app.game.model.melds import Meld
from app.game.model.tiles import Tile
from app.game.model.wang_tiles.wang_tile import WangTile


class GameState:
    # players: listはcreate_players（）で作成されるListの話
    def __init__(self, room_id: str, config:dict, players: list[Player], wall: Wall):
        self.room_id: str = room_id 
        self.config = config
        self.game_end: bool = False
        self.players: list[Player] = players
        self.wall: object = wall
        self.turn_index:int = 0  # 現在の手番インデックス
        self.turn_play_index: int = 0 # 現在のターン数(Default:1)
        self.winner_id: int = None  # 勝者のプレイヤーID
        self.win_type: str = None   # 和了タイプ（ツモ、ロンなど）
        self.loser_id: int  = None   # 敗者のプレイヤーID
        # analitics用
        self.player_transition: list = [] # プレーヤーの順番推移記録
        self.score_transition: list = []  # 各局終了時のsyanten推移記録
        # initialized flag
        self.initialized: bool = False
        # 表示用。デバグモード
        self.is_debug: bool = False
        # 4カン流局フラグ
        self.is_yonkan: bool = False
        # カンの数をカウントするための変数
        self.kan_count: int = 0

        # 人間プレイヤーのアクション待ちフラグと情報
        self.waiting_for_action: bool = False
        self.waiting_player_id:int = -1
        self.waiting_action_type:str = None   # "discard" | "tsumo" | "reaction"
        self.waiting_action_tile: Tile = None
        self.waiting_options: list[Meld] = None       # 選択肢

    @property
    def current_player(self) -> Player:
        return self.players[self.turn_index]
    
    # ワン牌のプロパティ
    @property
    def wang_tiles(self):
        return self.wang_tile

    def __repr__(self):
        return f"プレイヤー: {[p.id for p in self.players]}"
    
    def to_dict(self):
        return {
            "config": self.config,
            "game_end": self.game_end,      
            "players": [p.to_dict() for p in self.players],  # Playerもdict化が必要
            "wall_count": len(self.wall.wall_tiles),
            "turn_index": self.turn_index,
            "turn_play_index": self.turn_play_index,
            "winner_id": self.winner_id,
            "win_type": self.win_type,
            "loser_id": self.loser_id,
            "player_transition": self.player_transition,
            "score_transition": self.score_transition
        }
