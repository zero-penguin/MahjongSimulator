from app.game.model.game_state import GameState
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict


def log_state(game_state: GameState, player_id:int, shanten_num: int):
    game_state.player_transition.append(player_id)
    game_state.score_transition.append(shanten_num)

def plot_shanten_progress(game_state):
    X_raw = game_state.player_transition  # [1,2,3,4,1,2,3,4,...]
    Y = game_state.score_transition

    # 出現回数をカウントしてユニークにする
    counter = defaultdict(int)
    X_unique = []
    for x in X_raw:
        counter[x] += 1
        X_unique.append(f"{x}_{counter[x]}")  # 例: 1_1, 2_1, ..., 1_2

    fig, ax = plt.subplots()
    ax.plot(X_unique, Y, marker='o')
    plt.title('Shanten Number Progression')
    ax.set_xlabel('Player ID (appearance count)')
    ax.set_ylabel('Shanten Number')
    ax.invert_yaxis()  # Shanten数は小さいほど良いので
    plt.xticks(rotation=90)  # X軸ラベルを縦に表示
    plt.grid()
    plt.show()

