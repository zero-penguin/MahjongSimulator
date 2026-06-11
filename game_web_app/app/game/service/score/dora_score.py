from app.game.model.tiles import Tile
from app.game.model.game_state import GameState
from app.game.model.players import Player

def calculate_dora_score(game_state: GameState, winner:Player):
    dras = list[Tile]()
    dras.append(game_state.wall.wang_tile.dora_display_indicator.tile)
    if game_state.wall.wang_tile.ura_dora_display_indicator.is_open:
        dras.append(game_state.wall.wang_tile.ura_dora_display_indicator.tile)
    for dradisp in game_state.wall.wang_tile.kandora_display_indicator:
        if dradisp.is_open:
            dras.append(dradisp.tile)
    for dradisp in game_state.wall.wang_tile.ura_kandora_display_indicator:
        if dradisp.is_open:
            dras.append(dradisp.tile)

    if len(dras) > 0:
        for tile in winner.conceal:
            if tile.tile_id is dradisp:
                winner.hand.append("dragon")
            if tile.red: #赤ドラ
                winner.hand.append("red")
        for meld in winner.melds:
            dora_searched = meld.tiles
            for tile in dora_searched:
                if tile.tile_id is dradisp:
                    winner.hand.append("dragon")
                if tile.red: #赤ドラ
                    winner.hand.append("red")
