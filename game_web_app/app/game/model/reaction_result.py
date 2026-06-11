from app.game.model.melds import Meld
from dataclasses import dataclass
from typing import Optional

@dataclass
class ReactionResult:
    is_win: bool = False
    win_type: Optional[str] = None  # "ron" or "tsumo"
    winner = None
    loser = None
    is_meld: bool = False
    meld_player_id: int = None
    requier_human_action = False
    action_type = None
    options:list[Meld] = None
    ron_player_id = None
    pon_player_id = None
    chi_player_id = None
    kan_player_id = None


