from app.game.service.round_end_service import end_round

def yonkan_phase(result,game_state,room_state):

    # yonkan_phase.pyの初期値設定
    is_yonkan_count = 0

    # 4人以上がカンをしているか確認
    for player in game_state.players:
        if player.exclude_kan == True:
            is_yonkan_count += 1
    #２人以上で1局累計４カン以上行なった場合、4カン流れとする
    if is_yonkan_count >= 2:
        if game_state.kan_count == 4:
            game_state.is_yonkan = True
            end_round(
                room_state,
                win_type="",
                winner=None,
                loser=None,
            )
        # 4カン流局でない場合は、resultを返す
        else:
            return result
    # 四槓子の実装（仮）,このルートは現状
    elif is_yonkan_count == 1:
        if game_state.kan_count == 4:
            ########四槓子の実装予定地########
            return result
        # １人のプレイヤーが５回以上カンをした場合は流局にする
        elif game_state.kan_count >= 5:
            game_state.is_yonkan = True
            end_round(
                room_state,
                win_type="",
                winner=None,
                loser=None,
            )



