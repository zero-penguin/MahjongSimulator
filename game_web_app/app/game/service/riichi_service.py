from app.engine.judgement import Judge
from app.game.model.jongs import Jong
from app.game.model.game_state import GameState

# Judgeを呼び出しリーチの判定を行う。
# その後、リーチしたプレイヤーのis_riichiフラグをTrueにする。

def riichi_phase(jong: Jong, game_state: GameState):
    player = game_state.current_player
    can_riichi = Judge.can_riichi(jong=jong, player=player)
    game_state.current_player.can_calls["riichi"] = True
    if can_riichi:
        if player.ai_mode:
            Judge.riichi(jong=jong, player=player)
            print(f"Player {game_state.current_player.id} がリーチ宣言！")
        else:
            # player.meld_type = ""
            pass

