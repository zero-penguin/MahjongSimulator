from app.game.model.jongs import Jong
from app.game.model.hands import Hand
from app.game.model.game_state import GameState
from app.game.model.players import Player
from app.game.service.shanten_service import Shanten

def calculate_tenpai(jong: Jong, game_state: GameState):
    """流局時のテンパイ"""
    hand_id = "tenpai"
    tenpaicnt = 0
    for player in game_state.players:
        shanten = Shanten(jong=jong, conceal=player.conceal, melds=player.melds)
        if shanten < 1:
            tenpaicnt += 1
            player.hand.append(hand_id)
    
    tenpaipoint_add = 0
    tenpaipoint_ext = 0
    if tenpaicnt == 0:
        print(f"全員ノーテン")
    elif tenpaicnt == 1:
        tenpaipoint_add = 1500
        tenpaipoint_ext = 500
    elif tenpaicnt == 2:
        tenpaipoint_add = 1000
        tenpaipoint_ext = 1000
    elif tenpaicnt == 3:
        tenpaipoint_add = 500
        tenpaipoint_ext = 1500
    elif tenpaicnt == 4:
        print(f"全員テンパイ")

    if tenpaipoint_add > 0:
        for player in game_state.players:
            if len(player.hand) > 0:
                print(f"{player}テンパイ加算:{tenpaipoint_add}")
                player.points += tenpaipoint_add
            else:
                print(f"{player}ノーテン減算:{tenpaipoint_ext}")
                player.points -= tenpaipoint_ext
    

def calculate_score(winner: Player, win_type: str, loser: Player, game_state: GameState):
    """
    点数計算（仮実装）
    """
    is_winner_parent = winner.is_parent

    # 翻符(暫定)
    hands = list[Hand]()
    print(f"hands={winner.hand}")
    for hand_id in winner.hand:
        hand = Hand()
        hand.hand_id = hand_id
        if hand_id == "menzen":
            hand.fu = 30
            if win_type == "tsumo": #門前清摸和
                hand.fu = 20
        elif hand_id == "meld":
            hand.fu = 20
        elif hand_id == "dragon":
            hand.han = 1
        elif hand_id == "riichi":
            hand.han = 1
        elif hand_id == "rinshan_kaiho":
            hand.han = 1
        print(f"hands={hand}")
        hands.append(hand)

    # 翻符→点(暫定)
    point_parent = 0
    point_child = 0
    for hand in hands:
        if hand.fu == 30:
            point_parent += 9600
            point_child += 6400
        elif hand.fu == 20:
            point_parent += 6000
            point_child += 4000
        if hand.han == 1:
            point_parent += 1000
            point_child += 1000

    # 点計算(暫定)
    if win_type == "ron":
        if is_winner_parent:
            return {winner: +point_parent, loser: -point_parent}
        else:
            return {winner: +point_child, loser: -point_child}

    if win_type == "tsumo":
        result = {}
        for p in game_state.players:
            if p == winner:
                if is_winner_parent:
                    result[p] = point_parent
                else:
                    result[p] = point_child
            else:
                if is_winner_parent:
                    result[p] = - point_parent % 3
                else:
                    if p.is_parent:
                        result[p] = - point_child % 2
                    else:
                        result[p] = - point_child % 4

        return result
