from app.game.service.game_initializer import initialize_game
from app.game.service.round_service import start_round
from app.game.service.turn_service import turn_progress
from app.engine.judgement import Judge
from app.game.service.analytics_service import plot_shanten_progress    

if __name__ == "__main__":
    kyoku_num = 300  # 実行する局数
    game_end_flag = False # ゲーム終了フラグ
    # 1. ゲーム初期化
    game_state = initialize_game()
    print("初期化後 GameState:")
    print(game_state)
    print("局数",kyoku_num)

    # 2. 局開始（配牌）
    game_state = start_round(game_state)

    # 配牌後の確認
    for p in game_state.players:
        print(f"Player {p.id} ({p.seat_wind}) の手牌: {[t.tile_id for t in p.hand]}")
    print("山の残り牌数:", len(game_state.wall.tiles))

    # ３. 局開始（配牌）
    while kyoku_num > 0 and game_end_flag == False:
        if game_state is None:
            break
        game_state = turn_progress(game_state)
        # 毎局の確認
        if game_state is not None and game_state.players is not None:
            for p in game_state.players:
                if Judge.is_win(p.hand):
                    print(f"Player {p.id} ({p.seat_wind}) が和了しました！")
                    break
                else:
                    print(f"Player {p.id} ({p.seat_wind}) の手牌: {[t.tile_id for t in p.hand]}")
                    print(f"Player {p.id} ({p.seat_wind}) の鳴き: {[m for m in p.melds]}")
                    if game_state.game_end:
                        print("ゲーム終了")
                        print("勝者はPlayer",game_state.winner_id,"点数は",game_state.players[game_state.winner_id - 1].points)
                        print()
                        print("各プレイヤーの最終点数:")
                        for p in game_state.players:
                            print(f"Player {p.id} ({p.seat_wind}): {p.points}点")
                        
                        print("山の残り牌数:", len(game_state.wall.tiles))
                        game_end_flag = True
                        break
                    else:
                        kyoku_num -= 1
                if game_end_flag:
                    break
        if game_state is not None and game_state.players is not None:
            print("山の残り牌数:", len(game_state.wall.tiles))

    # analytics用グラフ表示
    plot_shanten_progress(game_state)