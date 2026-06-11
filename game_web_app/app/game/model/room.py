from app.game.model.jongs import Jong
from app.game.model.game_state import GameState
from app.game.model.round_state import RoundState
from app.game.model.tiles import Tile
from pydantic import BaseModel


# 待ち合わせリクエストユーザ(APIが受け取るjsonの型)
class RequestMeetPlayer(BaseModel):
    player_id: int = -1
    player_name: str = ""
    ai_mode: bool = True
    cpu: str =""

# 待ち合わせリクエストmain(APIが受け取るjsonの型)
class RequestMeet(BaseModel):
    room_id: str = ""
    jong_id: str = ""
    players: list[RequestMeetPlayer] = None
    display_player: str = ""
    is_spectating: str = ""


class RoomPlayer:
    def __init__(self):
        self.id:int = -1
        self.name:str = ""
        self.ai_mode:bool = True     # AIモードフラグ
        self.cpu:str = ""
        self.points:int = 0          # 点数
        self.is_parent:bool = False
        self.wind:int = 0


class RoomState:
    """
    卓 を管理するクラス
    """
    def __init__(self, room_id: str, jong_id: str):
        self.room_id = room_id
        self.jong = Jong.GetJong(jong_id=jong_id)
        self.game_states = list[GameState]()
        self.players = dict[int, RoomPlayer]()
        self.room_end = False
        # 初期局状態（東1局、本場0、親はプレイヤー1）
        self.round_state = RoundState(winds=self.jong.seat_winds)

    def current_game(self) -> GameState:
        if len(self.game_states)>0:
            return self.game_states[len(self.game_states)-1]
        return None

    def get_kamicha(self, seat:int):
        kamicha = seat + 1
        if kamicha > len(self.players):
            kamicha = 1
        return kamicha

    def get_toimen(self, seat:int):
        toimen = seat + 2
        if toimen > len(self.players):
            toimen = toimen - len(self.players) 
        return toimen

    def get_shimocha(self, seat:int):
        shimocha = seat - 1
        if shimocha <= 0:
            shimocha = len(self.players)
        return shimocha

    def get_ranking(self) -> list[RoomPlayer]:
        """順位リザルト"""
        rankdic = dict[int, int]()
        for player_id in self.players:
            rankdic[player_id] = self.players[player_id].points
        rankdic = dict(sorted(rankdic.items(), key=lambda x:x[1], reverse=True))
        result = list[RoomPlayer]()
        for player_id in rankdic:
            result.append(self.players[player_id])
        return result

    @staticmethod
    def initialize_room(request: RequestMeet) -> RoomState:
        """
        ゲーム初期化処理
        - プレイヤー生成（AIモード / 名前反映）
        - 初期局状態生成
        - GameState 作成
        """

        # print(f"room_id={request.room_id}, jong_id={request.jong_id}")
        room_state = RoomState(room_id=request.room_id, jong_id=request.jong_id)
        # print(f"players:{request.players}")
        wind = 0
        for meet_player in request.players:
            wind = wind + 1 # こっちの書き方にすることでインスタンスが変わる
            room_player = RoomPlayer()
            room_player.player_id = meet_player.player_id
            room_player.name = meet_player.player_name
            room_player.ai_mode = meet_player.ai_mode
            room_player.cpu = meet_player.cpu
            room_player.points = 25000
            room_player.wind = wind
            room_state.players[meet_player.player_id] = room_player

        return room_state
    