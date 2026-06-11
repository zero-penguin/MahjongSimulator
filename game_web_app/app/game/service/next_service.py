from app.game.model.room import RoomState

def reset_for_next_round(room_state: RoomState):
    game_state = room_state.current_game()
    # 手牌・副露・捨て牌リセット
    for player in game_state.players:
        player.conceal.clear()
        player.melds.clear()
        player.discards.clear()
        player.is_riichi = False
        player.is_meldsed = False
        player.exclude_pon = False
        player.exclude_chi = False
        player.exclude_kan = False
        player.count_banmen = 0


    # 山を作り直す
    game_state.wall.shuffle()

    # 親から開始
    game_state.turn_index = room_state.round_state.dealer_id
