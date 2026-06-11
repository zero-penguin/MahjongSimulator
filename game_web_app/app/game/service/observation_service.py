from app.game.model.game_state import GameState
from app.game.model.players import Player

def observe_players(players_info: list[dict] = None) -> list[Player]:
    """
    プレイヤー生成
    - players_info がある場合は name / ai_mode を反映
    - 4人固定
    """
    players = []
    if players_info:
        for i, info in enumerate(players_info):
            player = Player(
                player_id=i + 1,
                name=info.get('name', f"Player{i+1}"),
                points=25000,
                seat_wind=["東","南","西","北"][i],
            )
            players.append(player)
            print(str(info.get('ai_mode', "false")).lower())
    else:
        for i in range(4):
            player = Player(
                player_id=i + 1,
                name=f"Player{i+1}",
                points=25000,
                seat_wind=["東","南","西","北"][i],
            )
            players.append(player)

    return players
