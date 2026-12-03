"""Chess rating chart generator for Chess.com and Lichess."""

import os
from datetime import datetime, timezone
from typing import Optional, Union

import asciichartpy as ac
import chessdotcom as chessdotcom
import lichess.api as lichess
from chessdotcom import Client

import env_manager as EM


class ChessManager:
    """Base class for Chess.com and Lichess managers."""

    USERNAME: Optional[str] = None

    @classmethod
    def set_username(cls, username: str) -> None:
        cls.USERNAME = username

    @classmethod
    def get_ratings_plot(cls, ratings: list[int]) -> str:
        """Generate ASCII chart from a chronologically sorted ratings list."""
        if not ratings:
            return "No games found."

        # Ensure the list is oldest → newest (required for clean asciichartpy output)
        if ratings and ratings[0] > ratings[-1]:
            ratings = ratings[::-1]

        return ac.plot(
            ratings,
            {
                "height": EM.RATING_CHART_HEIGHT,
                "format": "{:4.0f}",
            },
        )


class ChessComManager(ChessManager):
    """Chess.com specific logic."""

    @classmethod
    def get_games(cls) -> list:
        Client.request_config["headers"]["User-Agent"] = (
            "chess-rating-chart (https://github.com/mmzeynalli/chess-rating-chart)"
        )
        games = chessdotcom.get_player_games(
            cls.USERNAME, max_games=EM.LAST_N_GAMES
        ).json["games"]

        # Return in the order the API gives us (oldest first for recent games slice)
        return games[: EM.LAST_N_GAMES]

    @classmethod
    def get_ratings_from_games(cls, games: list) -> list[int]:
        ratings = []
        for game in games:
            if game["white"]["username"].lower() == cls.USERNAME.lower():
                ratings.append(game["white"]["rating"])
            else:
                ratings.append(game["black"]["rating"])
        return ratings


class LichessManager(ChessManager):
    """Lichess specific logic."""

    @classmethod
    def get_games(cls) -> list:
        return lichess.user_games(
            cls.USERNAME,
            max=EM.LAST_N_GAMES,
            perf_type=None,
            color=None,
        )

    @classmethod
    def get_ratings_from_games(cls, games: list) -> list[int]:
        username = (cls.USERNAME or "").lower()
        ratings = []
        for game in games:
            for color in ("white", "black"):
                player = game.get("players", {}).get(color, {})
                name = player.get("user", {}).get("name", "")
                if name.lower() == username and "rating" in player:
                    ratings.append(player["rating"])
                    break
        # Lichess returns newest-first → reverse so oldest rating is first
        return ratings[::-1]


def main() -> None:
    """Entry point for the GitHub Action."""
    username = os.getenv("INPUT_USERNAME")
    if not username:
        print("No username provided.")
        return

    ChessManager.set_username(username)

    provider = os.getenv("INPUT_PROVIDER", "chess.com").lower()

    if provider == "chess.com":
        games = ChessComManager.get_games()
        ratings = ChessComManager.get_ratings_from_games(games)
        plot = ChessComManager.get_ratings_plot(ratings)
    elif provider == "lichess":
        games = LichessManager.get_games()
        ratings = LichessManager.get_ratings_from_games(games)
        plot = LichessManager.get_ratings_plot(ratings)
    else:
        print(f"Unknown provider: {provider}")
        return

    print(plot)


if __name__ == "__main__":
    main()
