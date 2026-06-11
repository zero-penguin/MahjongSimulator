import copy
from app.game.model.room import RoomState
from app.game.model.game_state import GameState
from app.game.model.players import Player
from app.game.model.tiles import Tile
from app.game.service.score_service import calculate_score, calculate_tenpai
from app.game.service.score.dora_score import calculate_dora_score
from app.game.service.score.riichi_score import calculate_riichi_score
from app.engine.judgement import Judge
from app.game.service.shanten_service import Shanten
from app.game.model.hands import Hand

# game/service/round_end_service.py

def end_round(
    room_state: RoomState,
    winner:Player,
    win_type: str,
    loser=None,
    tile=None
):
    """
    局終了処理（和了）
    """
    game_state = room_state.current_game()
    # ゲーム終了判定（仮実装）
    game_state.game_end = True

    game_state.win_type = win_type
    if(winner is None):
        game_state.winner_id = None
    else:
        game_state.winner_id = winner.id
        # リーチありなら裏ドラめくる
        if winner.is_riichi:
            game_state.wall.wang_tile.ura_dora_display_indicator.is_open = True
            for i in range(1,len(game_state.wall.wang_tile.kandora_display_indicator)):
                game_state.wall.wang_tile.ura_kandora_display_indicator[i-1].is_open = game_state.wall.wang_tile.kandora_display_indicator[i-1].is_open
            
    if(loser is None):
        game_state.loser_id = None
    else:
        game_state.loser_id = loser.id

    if game_state.winner_id is None:
        if game_state.is_yonkan:
            print("4カン流局")
        else:
            # テンパイ云々は後々。
            print("流局")
            calculate_tenpai(jong=room_state.jong, game_state=game_state)

    else:
        print(game_state.winner_id, "が", game_state.win_type, "で和了！")

        # 副露
        if len(winner.melds) == 0:
            # 門前
            winner.hand.append("menzen")
        else:
            winner.hand.append("meld")

        #ドラ翻点数計算
        calculate_dora_score(game_state, winner)
        
        #リーチ点数計算
        calculate_riichi_score(game_state, winner)

        # ① 点数計算
        score_result = calculate_score(
            winner=winner,
            win_type=win_type,
            loser=loser,
            game_state=game_state,
        )
        print("スコアデルタ",score_result)

        # ② 点数移動
        for game_state.player, delta in score_result.items():
            game_state.player.points += delta

    # 卓情報に変動した得点を更新
    for player in game_state.players:
        for player_id in room_state.players:
            meet_player = room_state.players[player_id]
            if(meet_player.wind == player.id):
                meet_player.points = player.points
                print(f"player:{meet_player.name}, point:{meet_player.points}")
        # トんだら順位リザルト
        if(player.points < 0):
            room_state.room_end = True

    if(not room_state.room_end):
        # ③ 親継続判定
        old_oya_id = room_state.round_state.dealer_id
        old_oya = game_state.players[old_oya_id - 1]

        is_rotate = False
        if game_state.winner_id is None:
            # 流局
            # 親がテンパイしているか
            if not game_state.is_yonkan:
                # 親がテンパイしていなければ親流れ。
                shanten = Shanten(jong=room_state.jong, conceal=game_state.players[old_oya_id].conceal, melds=game_state.players[old_oya_id].melds)
                if shanten > 0:
                    is_rotate = True
        elif winner == old_oya:
            # 親和了 → 連荘
            is_rotate = False
        else:
            is_rotate = True
    
        # 親流れ
        if is_rotate:
            old_oya.is_parent = False
            room_state.round_state.honba = 0
            new_dealer_id = (room_state.round_state.dealer_id) % len(game_state.players)
            new_oya = game_state.players[new_dealer_id]
            new_oya.is_parent = True
            
            room_state.round_state.dealer_id = new_dealer_id
            room_state.round_state.round_number += 1

            # 風移動
            for player_id in room_state.players:
                room_state.players[player_id].wind -= 1
                if(room_state.players[player_id].wind < 1):
                    room_state.players[player_id].wind = 4
            
            # winds一週したら順位リザルト
            if(len(room_state.round_state.winds) < room_state.round_state.round_number):
                room_state.room_end = True
        else:
            room_state.round_state.honba += 1

    return game_state
