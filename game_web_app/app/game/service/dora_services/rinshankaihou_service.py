from app.game.model.reaction_result import ReactionResult
from app.game.model.room import RoomState
from app.game.model.players import Player
from app.engine.judgement import Judge
from app.game.service.round_end_service import end_round

def rinshan_kaihou_service(room_state:RoomState, player:Player):
    # アガり判定
    rinshan_kaihou_flag = False
    rinshan_kaihou_flag = Judge.is_win(jong=room_state.jong, player=player)
    if rinshan_kaihou_flag == True:
        # 役フラグON
        player.hand.append("rinshan_kaiho")
        #ゲーム終了
        end_round(
            room_state,
            winner=player,
            loser=None,
            # 暫定対処　リンシャンカイホウ時はツモ扱い
            win_type="rinshan_kaiho"
        )
    else:

        print("リンシャンカイホウの和了判定に失敗")

