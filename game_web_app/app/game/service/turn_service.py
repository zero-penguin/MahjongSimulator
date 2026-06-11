import random
from app.game.model.room import RoomState
from app.game.model.game_state import GameState
from app.game.model.reaction_result import ReactionResult
from app.game.model.players import Player
from app.game.model.tiles import Tile
from app.game.model.discards import Discard
from app.engine.judgement import Judge
from app.game.service.reaction_service import reaction_phase
from app.game.service.round_end_service import end_round
from app.game.service.analytics_service import log_state
from app.game.service.boy_ai_service import ai_choose_discard_tile
from app.game.model.turn_action import TurnAction
from app.game.service.riichi_service import riichi_phase
from app.game.service.tumo_service import tumo_phase
from app.game.service.melds_service import kakan_phase, ankan_phase
from app.game.service.shanten_service import Shanten

def turn_progress(room_state: RoomState):
    """
    1ターン進行処理
    - ツモ
    - プレイヤー行動
    - 他家反応
    """

    game_state = room_state.current_game()

    # すでに入力待ちなら何もしない
    if game_state.waiting_for_action:
        print(f"入力待ち")
        return game_state
    
    current_player = game_state.current_player
    game_state.waiting_player_id = current_player.id

    # 鳴き可能フラグ初期化
    for player in game_state.players:
        player.can_calls = dict[str, bool]()
        # print(f"player:{player}")

    print(f"waiting_action_type:{game_state.waiting_action_type}")
    if game_state.waiting_action_type == "tsumo":

        wall = game_state.wall
        # 現在のプレイヤーのターン開始ログ
        print(f"\n=== Player {current_player.id} のターン開始 ===")
        current_player.count_banmen += 1
        print(f"局中内ターン数: {current_player.count_banmen}回")
        # 現在のターン数更新
        game_state.turn_play_index += 1

        # ======================
        # ツモフェーズ
        # ======================
        tumo_phase(current_player, wall)

        # ======================
        # 行動フェーズ
        # ======================

        # 人間プレイヤーの行動選択クラスのクラス変数初期化
        turn_action = None

        # analytics用ログ記録
        shanten = Shanten(jong=room_state.jong, conceal=current_player.conceal, melds=current_player.melds)
        log_state(game_state,current_player.id, shanten)
        print(f"shanten:{shanten}")

        # 暗槓
        ankan_phase(room_state=room_state, player=current_player)

        # リーチ　判定
        if shanten == 0 and current_player.is_riichi == False:
            if current_player.exclude_pon == False and current_player.exclude_chi == False and current_player.exclude_kan == False:
                riichi_phase(room_state.jong, game_state)

        #ツモ和了 判定　アクション
        if shanten < 0:
            current_player.can_calls["tsumo"] = True
            if current_player.ai_mode:
                if Judge.is_win(jong=room_state.jong, player=current_player) == True:
                    print(f"Player {current_player.id} がツモ和了！")
                    end_round(
                        room_state,
                        winner=current_player,
                        loser=None,
                        win_type="tsumo"
                    )
                    return game_state
        
        game_state.waiting_action_type = "discard"
        if not current_player.ai_mode:
            game_state.waiting_for_action = True
            print(f"入力待ち")
            return game_state
    
    discard_tile:Tile = game_state.waiting_action_tile
    if game_state.waiting_action_type == "discard":

        #アクション：打牌
        # プレイヤーがAIの場合
        if current_player.ai_mode:
            discard_tile_id = ai_choose_discard_tile(player=current_player, jong=room_state.jong, wall=game_state.wall)  # ランダムに打牌を選択
            for tile in current_player.conceal:
                if tile.index == discard_tile_id:
                    discard_tile = tile
                    break
            if discard_tile:
                current_player.conceal.remove(discard_tile)
                print(f"AIPlayer {current_player.id} が打牌: {discard_tile.tile_id}")
            # current_player.discards.append(Discard(discard_tile))
        else:
        # プレイヤーが人間の場合   
            # 人間プレイヤー → 打牌選択待ち
            # game_state.waiting_for_action = True
            # game_state.waiting_player_id = current_player.id
            # game_state.waiting_action_type = "discard"
            # game_state.waiting_options = current_player.conceal
            discard = current_player.discards[len(current_player.discards)-1]
            discard_tile = discard.tile
            if discard:
                print(f"discardtile:{discard_tile.index}")
                current_player.conceal.remove(discard_tile)
                print(f"Player {current_player.id} が打牌: {discard_tile.tile_id}")
            # return game_state

        current_player.conceal.sort(key=lambda t: t.sort_order)
        game_state.waiting_action_type = "reaction"

    if game_state.waiting_action_type == "reaction":
        
        # ======================
        # 反応フェーズ（他家の副露/ロン判定）
        # ======================
        print(f"discard:{discard_tile}")
        reaction = reaction_phase(room_state=room_state, discard_tile=discard_tile)
        print(f"reaction:{reaction}")

        # リアクションフェーズ終了後、人間プレイヤーは待ち状態
        if reaction.requier_human_action:
            print(f"人間様の選択待ち")
            # 人間プレイヤー → 反応選択待ち
            game_state.waiting_for_action = True
            game_state.waiting_player_id = reaction.meld_player_id #if reaction.is_meld else current_player.id
            # game_state.waiting_action_type = reaction.action_type
            game_state.waiting_options = reaction.options
            return game_state
        game_state.waiting_action_tile = None
        game_state.waiting_player_id = ""
        game_state.waiting_options = None

        if reaction.is_win:
            end_round(
                room_state,
                winner=reaction.winner,
                win_type=reaction.win_type,
                loser=reaction.loser
            )
        elif reaction.is_meld:
            # 副露成立で手番を移動
            game_state.turn_index = (reaction.meld_player_id) - 1
            if len(game_state.wall.wall_tiles)==0:
                end_round(
                    room_state,
                    win_type="",
                    winner=None,
                    loser=None,
                )
        else:
            # 反応なし → 次の手番へ
            if len(game_state.wall.wall_tiles)>0:
                # 次のプレイヤーに手番を進める
                game_state.turn_index += 1
                if game_state.turn_index >= len(game_state.players):
                    game_state.turn_index = 0
            else:
                print(f"moge")
                end_round(
                    room_state,
                    win_type="",
                    winner=None,
                    loser=None,
                )
        
        game_state.waiting_action_type = "tsumo"
        game_state.waiting_for_action = False

    return game_state