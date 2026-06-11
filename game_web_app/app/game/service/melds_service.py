from app.engine.judgement import Judge
from app.game.service.player_service import get_right_player_id
from app.game.model.tiles import Tile
from app.game.model.melds import Meld
from app.game.model.room import RoomState
from app.game.model.game_state import GameState
from app.game.model.players import Player
from app.game.model.discards import Discard
from app.game.model.reaction_result import ReactionResult
from app.game.service.dora_services.dora_service import kan_dora_display_phase, ura_kan_dora_display_phase
from app.game.service.dora_services.rinshankaihou_service import rinshan_kaihou_service

def pon_phase(result: ReactionResult, discard: Discard, room_state: RoomState, player: Player, from_player_id:int):
    game_state = room_state.current_game()
    if Judge.can_pon(player, discard.tile):
        player.can_calls["pon"] = True
        is_pon = False
        if player.ai_mode:
            # AIプレイヤーなら自動でカンを選択
            if not player.cpu or player.cpu.call_meld(jong=room_state.jong, wall=room_state.current_game().wall, discard=discard.tile):
                is_pon = True
        else:
            if player.meld_type == "pon":
                # 選択済み
                is_pon = True
            elif player.meld_type == "":
                # 人間プレイヤーなら選択肢を与える
                result.pon_player_id = player.id
                result.meld_player_id = player.id
                result.requier_human_action = True
                result.action_type = "pon"
                melds = list[Meld]()
                melds.append(Meld(meld_type="pon", meld_branch="pon", tiles=[discard.tile]))
                result.options= melds
                print(f"pon call待ち")
                return result

        if is_pon:
            # ポンの実行
            Judge.pon(player=player, from_player_id=from_player_id, discard=discard)
            result.is_meld = True
            player.is_meldsed = True
            player.exclude_pon = True
            player.meld_type = ""
            result.meld_player_id = player.id
            return result

def chi_phase(result: ReactionResult, discard: Discard, room_state: RoomState, use_tiles: list[Tile], player: Player, from_player_id:int):
    game_state = room_state.current_game()
    # チーの判定
    if room_state.get_kamicha(room_state.current_game().current_player.id) == player.id:
        candidates = Judge.can_chi(player, use_tiles, discard.tile)
        if candidates:
            player.can_calls["chi"] = True
            is_chi = False
            if player.ai_mode:
                # AIプレイヤーなら自動でカンを選択
                if not player.cpu or player.cpu.call_meld(jong=room_state.jong, wall=room_state.current_game().wall, discard=discard.tile):
                    is_chi = True
            else:
                if player.meld_type == "chi":
                    # 選択済み
                    is_chi = True
                elif player.meld_type == "":
                    # 人間プレイヤーなら選択肢を与える
                    result.chi_player_id = player.id
                    result.meld_player_id = player.id
                    result.requier_human_action = True
                    result.action_type = "chi"
                    result.options = list[Meld]()
                    for candidate in candidates:
                        tiles = list[Tile]()
                        tiles.append(discard.tile)
                        for candidate_tile_id in candidate:
                            for tile in player.conceal:
                                if tile.tile_id == candidate_tile_id:
                                    tiles.append(tile)
                                    break
                        meld = Meld(meld_type="chi", meld_branch="chi", tiles=tiles)
                        result.options.append(meld)
                    print(f"chi call待ち")
                    return result

            if is_chi:
                #いまのところは一つ目の候補を自動選択
                selected_seq = candidates[0] 
                # チーの実行
                Judge.chi(player=player, selected_seq=selected_seq, from_player_id=from_player_id,discard=discard)
                result.is_meld = True
                player.is_meldsed = True
                player.exclude_chi = True
                player.meld_type = ""
                result.meld_player_id = player.id
                return result
                
def kan_phase(result: ReactionResult, discard: Discard, room_state:RoomState, player:Player, from_pleyer_id:int):
    # カンの判定
    if Judge.can_kan(player, discard.tile):
        player.can_calls["minkan"] = True
        is_kan = False
        if player.ai_mode:
            # AIプレイヤーなら自動でカンを選択
            if not player.cpu or player.cpu.call_meld(jong=room_state.jong, wall=room_state.current_game().wall, discard=discard.tile):
                is_kan = True
        else:
            if player.meld_type == "kan":
                # 選択済み
                is_kan = True
            elif player.meld_type == "":
                # 人間プレイヤーなら選択肢を与える
                result.kan_player_id = player.id
                result.meld_player_id = player.id
                result.requier_human_action = True
                result.action_type = "kan"
                result.options= [discard.tile]
                return result

        if is_kan:
            # カンの実行
            kan_player_desided = False
            Judge.kan(player, from_pleyer_id, discard)
            # ワン牌からカンドラ表示牌,裏カンドラ表示牌を追加する
            game_state = room_state.current_game()
            kan_dora_display_phase(game_state)
            ura_kan_dora_display_phase(game_state)
            # カンした場合、リンシャン牌から一枚ツモる
            Judge.kan_draw(game_state, player)
            # リンシャンカイホウ判定
            rinshan_kaihou_service(room_state, player)

            result.is_meld = True
            player.is_meldsed = True
            player.exclude_kan = True
            player.meld_type = ""
            result.meld_player_id = player.id
            game_state.kan_count += 1
            return result
        
def kakan_phase(room_state: RoomState):
    game_state = room_state.current_game()
    player = game_state.current_player
    if Judge.can_kakan(player=player):
        game_state.current_player.can_calls["kakan"] = True
        is_kakan = False
        if player.ai_mode:
            is_kakan = True
        else:
            if player.meld_type == "kan":
                # 選択済み
                is_kakan = True
            elif player.meld_type == "":
                # 人間プレイヤーなら選択肢を与える
                # player.meld_type = ""
                pass

        if is_kakan:
            Judge.kakan(player=player)
            # カンの数をカウント
            game_state.kan_count += 1
            # ワン牌からカンドラ表示牌,裏カンドラ表示牌を追加する
            kan_dora_display_phase(game_state)
            ura_kan_dora_display_phase(game_state)
            # カンした場合、リンシャン牌から一枚ツモる
            Judge.kan_draw(game_state=game_state, player=player)
            #リンシャンカイホウ判定
            rinshan_kaihou_service(room_state=room_state, player=player)
            player.exclude_kan = True
            player.meld_type = ""

def ankan_phase(room_state: RoomState, player: Player):
    game_state = room_state.current_game()
    if Judge.can_ankan(player):
        player.can_calls["ankan"] = True
        is_ankan = False
        if player.ai_mode:
            is_ankan = True
        else:
            if player.meld_type == "kan":
                # 選択済み
                is_ankan = True
            elif player.meld_type == "":
                # 人間プレイヤーなら選択肢を与える
                # player.meld_type = ""
                pass

        if is_ankan:
            Judge.ankan(player)
            # カンの数をカウント
            game_state.kan_count += 1
            # ワン牌からカンドラ表示牌,裏カンドラ表示牌を追加する
            kan_dora_display_phase(game_state)
            ura_kan_dora_display_phase(game_state)
            # カンした場合、リンシャン牌から一枚ツモる
            Judge.kan_draw(game_state, player)
            #リンシャンカイホウ判定
            rinshan_kaihou_service(room_state, player)
            # game_state.current_player.exclude_kan = True
            player.meld_type = ""
