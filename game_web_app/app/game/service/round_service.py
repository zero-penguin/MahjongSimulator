from app.game.model.room import RoomState, RoomPlayer
from app.game.model.game_state import GameState
from app.game.model.players import Player
from app.game.model.tiles import Tile
from app.game.model.wall import Wall
from app.game.service.player_service import create_players
import pdb

def start_round(room_state:RoomState) -> GameState:
    """
    局開始処理：
    - 山（Wall）生成
    - プレイヤーに初期手牌を配牌
    - 親は14枚、他は13枚
    - GameState を更新
    """

    # プレイヤー生成
    players = create_players(room_state)

    # GameState 作成
    game_state = GameState(
        room_id=room_state.room_id,
        config={'player_count': len(players),},
        players=players,
        wall=None,
    )
    room_state.game_states.append(game_state)

    players = game_state.players
    
    # 山（Wall）生成
    game_state.wall = Wall.create_wall(jong=room_state.jong)


    # 配牌
    for _ in range(13):
        for player in players:
            tile = game_state.wall.draw_tile()
            if tile:
                player.conceal.append(tile)

    # 親を探索して、14枚目の牌を指定する
    dealer = next(p for p in players if p.id == room_state.round_state.dealer_id)
    extra_tile = game_state.wall.draw_tile()
    print("親のプレイヤーID",dealer)

    # 親に14枚目の牌を配る
    if extra_tile:
        dealer.conceal.append(extra_tile)

    # 手牌を tile_id でソート
    for player in players:
        player.conceal.sort(key=lambda t: t.sort_order)
    
    game_state.waiting_action_type = "tsumo"
    game_state.waiting_player_id = game_state.current_player

    return game_state
