"""Quick sanity check that ratings are always oldest-first."""

from src.chess import ChessComManager, LichessManager, ChessManager


def test_chesscom_ordering():
    # Simulate 3 games: rating went 1500 → 1520 → 1480
    fake_games = [
        {"white": {"username": "test", "rating": 1500}, "black": {"username": "opp", "rating": 1400}},
        {"white": {"username": "opp", "rating": 1400}, "black": {"username": "test", "rating": 1520}},
        {"white": {"username": "test", "rating": 1480}, "black": {"username": "opp", "rating": 1390}},
    ]
    ChessManager.set_username("test")
    ratings = ChessComManager.get_ratings_from_games(fake_games)
    assert ratings == [1500, 1520, 1480], f"Chess.com ordering failed: {ratings}"
    print("Chess.com ordering ✓")


def test_lichess_ordering():
    # Lichess returns newest-first, so we simulate that
    fake_games = [
        {"players": {"white": {"user": {"name": "test"}, "rating": 1480}}},
        {"players": {"black": {"user": {"name": "test"}, "rating": 1520}}},
        {"players": {"white": {"user": {"name": "test"}, "rating": 1500}}},
    ]
    ChessManager.set_username("test")
    ratings = LichessManager.get_ratings_from_games(fake_games)
    assert ratings == [1500, 1520, 1480], f"Lichess ordering failed: {ratings}"
    print("Lichess ordering ✓")


if __name__ == "__main__":
    test_chesscom_ordering()
    test_lichess_ordering()
    print("All ordering tests passed!")
