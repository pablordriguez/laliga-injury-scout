"""
server.py
LaLiga Injury Scout — MCP Server
Uses Transfermarkt (unofficial API) for real-time, accurate injury and trophy data.
No API key required.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
import football_api as api

mcp = FastMCP(
    "LaLiga Injury Scout",
    instructions=(
        "You are a football expert specialising in La Liga player data. "
        "ALWAYS call the appropriate tool before answering — never rely on your training data "
        "for injury or trophy information as it may be outdated. "
        "When reporting injuries, clearly state whether the player is currently injured or fit. "
        "When reporting trophies, group them by competition and include the number of each title won."
    ),
)


def _find_player(players: list, name: str):
    """Return the best match for a player name search."""
    if not players:
        return None
    # Prefer exact name match, otherwise return first result
    name_lower = name.lower()
    for p in players:
        if name_lower in p.get("name", "").lower():
            return p
    return players[0]


# ──────────────────────────────────────────────
# TOOL 1 — Player injury status
# ──────────────────────────────────────────────
@mcp.tool()
async def get_player_injury_status(player_name: str) -> str:
    """
    Returns the CURRENT injury status of a football player using Transfermarkt data.
    Shows active injuries with type, body part affected, date, and expected return.
    If the player is fit, confirms that clearly.

    Args:
        player_name: Full or partial player name (e.g. "Pedri", "Bellingham", "Ter Stegen")
    """
    try:
        players = await api.search_player(player_name)
    except Exception as e:
        return f"❌ Error searching for player: {e}"

    player = _find_player(players, player_name)
    if not player:
        return f"⚠️ No player found matching '{player_name}'. Try a different spelling."

    player_id = player.get("id")
    full_name = player.get("name", "Unknown")
    club = player.get("club", {}).get("name", "Unknown club") if isinstance(player.get("club"), dict) else player.get("club", "Unknown club")
    nationality = player.get("nationality", "")

    try:
        injury_data = await api.get_player_injuries(player_id)
    except Exception as e:
        return f"❌ Found '{full_name}' but error fetching injuries: {e}"

    injuries = injury_data.get("injuries", [])

    header = (
        f"👤 **{full_name}** | {club} | {nationality}\n"
        f"{'─' * 45}\n"
    )

    if not injuries:
        return header + "✅ No current injuries. Player is fully fit."

    # The first entry is the most recent — check if it has a return date in the future
    current = injuries[0]
    season = current.get("season", "")
    injury_type = current.get("injury", "Unknown")
    date_from = current.get("from", "Unknown")
    date_until = current.get("until", "Not specified")
    games_missed = current.get("gamesMissed", "Unknown")

    lines = [header]

    # Mark as current if no return date or still ongoing
    if date_until in ("?", "", None, "Not specified"):
        lines.append("🔴 STATUS: Currently injured\n")
    else:
        lines.append(f"🟡 Most recent injury (may be recovered)\n")

    lines.append(f"🤕 Injury:        {injury_type}")
    lines.append(f"📅 Since:         {date_from}")
    lines.append(f"🏁 Return:        {date_until}")
    lines.append(f"❌ Games missed:  {games_missed}")
    lines.append(f"📆 Season:        {season}")

    if len(injuries) > 1:
        lines.append(f"\n📋 Previous injuries this year: {len(injuries) - 1}")
        for inj in injuries[1:4]:  # show up to 3 previous
            lines.append(
                f"  • {inj.get('from', '?')} — {inj.get('injury', '?')} "
                f"({inj.get('gamesMissed', '?')} games missed)"
            )

    return "\n".join(lines)


# ──────────────────────────────────────────────
# TOOL 2 — Player trophies and achievements
# ──────────────────────────────────────────────
@mcp.tool()
async def get_player_trophies(player_name: str) -> str:
    """
    Returns all trophies, titles, and achievements won by a football player
    according to Transfermarkt. Groups results by competition.

    Args:
        player_name: Full or partial player name (e.g. "Modric", "Messi", "Pedri")
    """
    try:
        players = await api.search_player(player_name)
    except Exception as e:
        return f"❌ Error searching for player: {e}"

    player = _find_player(players, player_name)
    if not player:
        return f"⚠️ No player found matching '{player_name}'."

    player_id = player.get("id")
    full_name = player.get("name", "Unknown")
    club = player.get("club", {}).get("name", "Unknown club") if isinstance(player.get("club"), dict) else player.get("club", "Unknown club")

    try:
        achievement_data = await api.get_player_achievements(player_id)
    except Exception as e:
        return f"❌ Found '{full_name}' but error fetching achievements: {e}"

    achievements = achievement_data.get("achievements", [])

    header = (
        f"🏆 **{full_name}** | {club}\n"
        f"{'─' * 45}\n"
    )

    if not achievements:
        return header + "No trophies or achievements found on Transfermarkt."

    total = sum(int(a.get("count", 1)) for a in achievements)
    lines = [header, f"Total titles: {total}\n"]

    for achievement in achievements:
        competition = achievement.get("name", "Unknown competition")
        count = achievement.get("count", 1)
        years = achievement.get("details", [])

        trophy_emoji = "🥇" if count >= 5 else "🏅"
        lines.append(f"{trophy_emoji} {competition}: {count}x")

        if years:
            year_list = ", ".join(str(y.get("year", y)) if isinstance(y, dict) else str(y) for y in years[:8])
            lines.append(f"   ({year_list})")

    return "\n".join(lines)


# ──────────────────────────────────────────────
# TOOL 3 — Compare two players' injury history
# ──────────────────────────────────────────────
@mcp.tool()
async def compare_player_injuries(player_one: str, player_two: str) -> str:
    """
    Compares the injury history of two football players side by side.

    Args:
        player_one: Name of the first player
        player_two: Name of the second player
    """
    report_one = await get_player_injury_status(player_one)
    report_two = await get_player_injury_status(player_two)

    separator = "\n" + "═" * 45 + "\n"
    return (
        "⚔️ INJURY COMPARISON\n"
        + "═" * 45 + "\n\n"
        + report_one
        + separator
        + report_two
    )


# ──────────────────────────────────────────────
# TOOL 4 — Full player report (injuries + trophies)
# ──────────────────────────────────────────────
@mcp.tool()
async def get_full_player_report(player_name: str) -> str:
    """
    Returns a complete player report combining current injury status
    and full trophy/achievement history.

    Args:
        player_name: Full or partial player name
    """
    injury_report = await get_player_injury_status(player_name)
    trophy_report = await get_player_trophies(player_name)

    return (
        injury_report
        + "\n\n" + "═" * 45 + "\n\n"
        + trophy_report
    )


if __name__ == "__main__":
    mcp.run()