"""
football_api.py
Client for the unofficial Transfermarkt API (https://transfermarkt-api.fly.dev)
Provides real-time injury status and trophy/achievement data for players.
No API key required — free and unlimited.
"""

import httpx

BASE_URL = BASE_URL = "http://localhost:8000"
HEADERS = {"User-Agent": "laliga-injury-scout/1.0"}


async def search_player(name: str) -> list:
    """Search for a player by name. Returns a list of matches."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{BASE_URL}/players/search/{name}",
            headers=HEADERS,
        )
        response.raise_for_status()
        return response.json().get("results", [])


async def get_player_injuries(player_id: str) -> dict:
    """
    Fetch current and historical injury data for a player from Transfermarkt.
    Returns actual current injuries, not a historical season log.
    """
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{BASE_URL}/players/{player_id}/injuries",
            headers=HEADERS,
            params={"page_number": 1},
        )
        response.raise_for_status()
        return response.json()


async def get_player_achievements(player_id: str) -> dict:
    """Fetch all trophies and achievements won by a player."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{BASE_URL}/players/{player_id}/achievements",
            headers=HEADERS,
        )
        response.raise_for_status()
        return response.json()


async def get_player_profile(player_id: str) -> dict:
    """Fetch general profile data for a player."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{BASE_URL}/players/{player_id}/profile",
            headers=HEADERS,
        )
        response.raise_for_status()
        return response.json()