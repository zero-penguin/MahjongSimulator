from app.engine.judgement import Judge
from app.game.service.analytics_service import log_state
from app.game.model.room import RoomState
from app.game.model.game_state import GameState
from app.game.model.players import Player
from app.game.model.discards import Discard
from app.game.model.reaction_result import ReactionResult
from app.game.service.shanten_service import Shanten

def ron_phase(result: ReactionResult, discard: Discard, room_state: RoomState, player: Player, from_player_id:int):
    
    if furiten_check(player, discard) == False:
        # ロン判定
        game_state = room_state.current_game()
        # もし相手の捨て牌を足した時に和了判定になるのなら
        conceal = player.conceal.copy()
        conceal.append(discard.tile)
        # if Judge.is_win(jong=room_state.jong, player=player) == True:
        shanten = Shanten(jong=room_state.jong, conceal=conceal, melds=player.melds)
        if shanten == -1:
            player.can_calls["ron"] = True
            print(f"Player {player.id} がロン可能！")
            # analytics用ログ記録
            log_state(game_state, game_state.current_player.id, shanten)

            is_ron = False
            if player.ai_mode:
                # AIプレイヤーなら自動でロンを選択
                is_ron = True
            else:
                if player.meld_type == "ron":
                    is_ron = True
                    player.meld_type = ""
                elif player.meld_type == "":
                    # 人間プレイヤーなら選択肢を与える
                    result.ron_player_id = player.id
                    result.meld_player_id = player.id
                    result.requier_human_action = True
                    result.action_type = "ron"
                    return result
            
            if is_ron:
                Judge.ron(player, from_player_id, discard)
                result.is_win = True
                result.win_type = "ron"
                result.winner = player # 勝者
                result.loser = game_state.current_player # 敗者
                return result  # ゲーム終了
    else:
        # 振聴の場合はロンできないことを記録
        print(f"Player {player.id} は振聴のためロンできない")
        return 

"""フリテンチェック用関数"""
def furiten_check(player:Player, discard:Discard) -> bool:
    # 振聴の条件は以下のいずれか
    # 1. 自分の捨て牌にロン牌がある場合
    # 2. 
    # 3.

    # 1. 第一フリテンのチェック
    # もしロン牌が自分の捨て牌にある場合は振聴
    if discard in player.discards:
        return True
    else:
        #第一フリテンではない
        return False

    # 2.


    # 3.

