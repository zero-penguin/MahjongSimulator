from app.game.model.players import Player
from app.game.model.wall import Wall

def tumo_phase(player:Player, wall:Wall):
    if player.is_meldsed:
        print("副露直後のツモはスキップ")
        print(f"鳴き時の手牌: {[t.tile_id for t in player.conceal]}")
        print("ポン",player.exclude_pon,"チー",player.exclude_chi, "カン",player.exclude_kan)
        player.is_meldsed = False
        player.draw_tile = None
    else:
        if(player.count_banmen == 1 and player.is_parent):
            print("親の初回ツモはスキップ")
        else:
            drawn_tile = wall.draw_tile()
            player.draw_tile = drawn_tile
            print(f"ツモ:{drawn_tile}")
            if drawn_tile:
                player.conceal.append(drawn_tile)
                print(f"Player {player.id} がツモ: {drawn_tile.tile_id}")
                print(f"ツモ後の手牌: {[t.tile_id for t in player.conceal]}")
            else:
                print("ツモができませんでした。山牌が０の可能性あり")
                return 