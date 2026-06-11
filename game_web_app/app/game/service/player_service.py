from app.game.model.room import RoomState, RoomPlayer
from app.game.model.players import Player
from app.game.model.cpu import *

def create_players(room_state: RoomState) -> list[Player]:
    """
    プレイヤー生成
    - players_info がある場合は name / ai_mode を反映
    - 4人固定
    """

    players = list[Player]()
    for player_id in room_state.players:
        meet_player = room_state.players[player_id]

        player = Player()
        player.id = len(players)+1
        player.points = meet_player.points
        player.seat_wind = room_state.jong.seat_winds[len(players)].tile_name
        player.ai_mode = meet_player.ai_mode
        if len(players) == 0:
            player.is_parent = True
        if meet_player.ai_mode:
            if meet_player.cpu == "menzen":
                player.cpu = CpuMenzen()
            elif meet_player.cpu == "dragon":
                player.cpu = CpuDragon()
            elif meet_player.cpu == "chunchan":
                player.cpu = CpuChunchan()
            elif meet_player.cpu == "yaochu":
                player.cpu = CpuYaochu()
            else:
                player.cpu = CpuMeld()
            player.name = f"{meet_player.name}({player.cpu.name})"
        else:
            player.name = meet_player.name
        print(f"player{len(players)+1}:{player}")

        players.append(player)

    return players


def get_right_player_id(all_players, current_player):
    # 自分の位置（0〜3）を探す
    current_index = all_players.index(current_player)
    # 右隣（次のインデックス）を計算。
    if current_index == 3:
        right_player_index = 0
    else:
        right_player_index = current_index + 1
    # 右隣のプレイヤーのIDを返す
    return all_players[right_player_index].id