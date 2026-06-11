from app.game.model.room import RoomState
from app.game.model.game_state import GameState
from app.game.model.tiles import Tile
from app.game.model.discards import Discard
from app.game.service.player_service import get_right_player_id
from app.engine.judgement import Judge
from app.game.model.reaction_result import ReactionResult
from app.game.service.analytics_service import log_state
from app.game.service.ron_service import ron_phase
from app.game.service.melds_service import pon_phase, chi_phase, kan_phase, kakan_phase
from app.game.service.yonkan_service import yonkan_phase
from app.game.service.shanten_service import Shanten

def reaction_phase(room_state: RoomState, discard_tile: Tile) -> ReactionResult:
    
    result = ReactionResult()
    game_state = room_state.current_game()
    current_player = game_state.current_player
    use_tiles: list[Tile] = room_state.jong.use_tiles
    # 現在ターンのプレイヤーの捨て牌
    discard = Discard(tile=discard_tile)
    if not discard:
        return result

    for player in game_state.players:
        if player.id == current_player.id:
            continue  # 自分はスキップ
        # ======================
        # 他家反応フェーズ
        # ======================
        print(f"Player {player.id} の反応フェーズ開始: discard:{discard}")
        # print(f"player: {player}")

        # ロン判定
        shanten = Shanten(jong=room_state.jong, conceal=player.conceal, melds=player.melds)
        if shanten == 0:
            ron_phase(result=result, discard=discard, room_state=room_state, player=player, from_player_id=current_player.id)

        # 4カン判定
        yonkan_phase(result=result,game_state=game_state,room_state=room_state)

        # カンの判定
        kan_phase(result=result, discard=discard, room_state=room_state, player=player, from_pleyer_id=current_player.id)

        # 加槓
        kakan_phase(room_state=room_state)

        # ポンの判定
        if player.exclude_pon == False:
            pon_phase(result=result, discard=discard, room_state=room_state, player=player, from_player_id=current_player.id)

        # チーの判定
        if player.exclude_chi == False:
            chi_phase(result=result, discard=discard, room_state=room_state, use_tiles=use_tiles, player=player, from_player_id=current_player.id)
    
    return result
