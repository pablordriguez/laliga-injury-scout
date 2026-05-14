# System Architecture

## Flow Diagram

```
User (Claude Desktop)
        │
        │  Natural language question
        │  e.g. "Is Bellingham injured?"
        ▼
┌───────────────────┐
│   Claude LLM      │  ← Understands intent,
│   (Anthropic)     │    decides which tool to call
└────────┬──────────┘
         │  MCP tool call
         │  get_player_injury_status("Bellingham")
         ▼
┌───────────────────┐
│   MCP Server      │  ← Python / FastMCP
│   server.py       │    Runs locally
└────────┬──────────┘
         │  HTTP GET
         │  /players?search=Bellingham&league=140
         │  /injuries?player={id}&season=2024
         ▼
┌───────────────────┐
│  API-Football     │  ← Real-time data
│  (RapidAPI)       │    Free: 100 req/day
└────────┬──────────┘
         │  JSON response
         ▼
┌───────────────────┐
│   MCP Server      │  ← Formats the data
│   formats result  │    into readable text
└────────┬──────────┘
         │  Tool result
         ▼
┌───────────────────┐
│   Claude LLM      │  ← Generates final
│   composes answer │    natural language answer
└────────┬──────────┘
         │
         ▼
  User sees answer in Claude Desktop
```

## Components

| Component | Role | Technology |
|-----------|------|-----------|
| `server.py` | MCP server, exposes tools | Python, FastMCP |
| `football_api.py` | API-Football HTTP client | httpx (async) |
| Claude Desktop | MCP client + LLM interface | Anthropic |
| API-Football | Real-time injury data source | REST API (RapidAPI) |

## Available Tools

| Tool | Input | Description |
|------|-------|-------------|
| `get_player_injury_status` | `player_name: str` | Current/recent injuries for one player |
| `get_team_injury_report` | `team_name: str` | All injuries for a La Liga team |
| `compare_player_injuries` | `player_one, player_two: str` | Side-by-side injury comparison |

## API-Football Rate Limits (Free Tier)

- 100 requests / day
- Each player lookup uses ~2 requests (search + injuries)
- Each team report uses ~2 requests (search + injuries)
