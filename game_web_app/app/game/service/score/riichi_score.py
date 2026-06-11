from app.game.model.game_state import GameState
from app.game.model.players import Player

def calculate_riichi_score(game_state: GameState, winner: Player):
    # リーチ棒の点数計算
    if winner.is_riichi:
        winner.hand.append("riichi")
