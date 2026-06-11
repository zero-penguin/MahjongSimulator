import pytest
from app.game.service.game_initializer import initialize_game
from app.game.service.round_service import start_round
from app.game.service.turn_service import turn_progress

def test_initialize_game():
    game_state = initialize_game()

    assert len(game_state.players) == 4
    for p in game_state.players:
        assert p.points == 25000
        assert p.seat_wind in ['東', '南', '西', '北']

def test_start_round_deal_tiles():
    game_state = start_round(initialize_game())

    hand_counts = [len(p.hand) for p in game_state.players]

    assert 14 in hand_counts
    assert hand_counts.count(13) == 3

def test_wall_remaining_tiles():
    game_state = start_round(initialize_game())
    remaining = len(game_state.wall.tiles)

    assert remaining > 0
    assert remaining < 136

def test_single_turn_progress():
    game_state = start_round(initialize_game())
    before = len(game_state.wall.tiles)

    game_state = turn_progress(game_state)

    after = len(game_state.wall.tiles)
    assert after == before - 1

def test_hand_count_consistency():
    game_state = start_round(initialize_game())

    for _ in range(10):
        game_state = turn_progress(game_state)
        for p in game_state.players:
            assert len(p.hand) >= 0
            assert len(p.hand) <= 14

def test_wall_never_negative():
    game_state = start_round(initialize_game())

    for _ in range(100):
        if len(game_state.wall.tiles) == 0:
            break
        game_state = turn_progress(game_state)

    assert len(game_state.wall.tiles) >= 0

def test_meld_structure():
    game_state = start_round(initialize_game())

    for _ in range(20):
        game_state = turn_progress(game_state)

    for p in game_state.players:
        for meld in p.melds:
            assert meld is not None

def test_tile_integrity():
    game_state = start_round(initialize_game())

    for _ in range(20):
        game_state = turn_progress(game_state)

    for p in game_state.players:
        total_tiles = len(p.hand) + sum(len(m.tiles) for m in p.melds)
        assert total_tiles <= 14

def test_total_points_constant():
    game_state = start_round(initialize_game())
    total_before = sum(p.points for p in game_state.players)

    for _ in range(30):
        game_state = turn_progress(game_state)

    total_after = sum(p.points for p in game_state.players)
    assert total_before == total_after

def test_round_reset():
    game_state = start_round(initialize_game())

    for _ in range(30):
        game_state = turn_progress(game_state)

    for p in game_state.players:
        assert p.hand is not None
        assert p.melds is not None

