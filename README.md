# LaLiga Injury Scout

An MCP (Model Context Protocol) server that provides **real-time injury and trophy data for football players** directly inside Claude Desktop. Ask in natural language — Claude calls the tools, fetches live data from Transfermarkt, and answers you.

---

## Course Units Applied

| Unit | How it is used |
|------|---------------|
| **U1 – Generative AI & LLMs** | Claude acts as the conversational interface and reasoning engine. Chosen over GPT-4 because Claude Desktop has native MCP support, eliminating the need for middleware. |
| **U2 – Prompt Engineering** | The MCP server includes a system prompt with chain-of-thought guidance: Claude is instructed to always call a tool before answering, never rely on training data for injury or trophy info, and present results in a structured format. |
| **U3 – Transformers & APIs** | `football_api.py` calls the Transfermarkt REST API with async `httpx`, with timeout handling and `raise_for_status()` error propagation on every request. |
| **U6 – MCP (Model Context Protocol)** | The project is a fully functional MCP server built with FastMCP. It exposes four tools consumable by any MCP client, including Claude Desktop. |

---

## Architecture

```
User (Claude Desktop)
        │  "Is Pedri injured?"
        ▼
   Claude LLM  ──→  decides which tool to call
        │
        ▼
   MCP Server (server.py / FastMCP)
        │
        ▼
   Transfermarkt API (Docker local)  ──→  real-time JSON
        │
        ▼
   Formatted result  ──→  Claude composes answer
        │
        ▼
   User reads answer in Claude Desktop
```

> **Note:** When the Transfermarkt API is unavailable, Claude Desktop automatically falls back to web search as a secondary source, combining both results into a richer response.

Full architecture diagram: [`docs/architecture.md`](docs/architecture.md)

---

## Technologies Used

- **Python 3.11+**
- **FastMCP** (`mcp[cli]`) — MCP server framework
- **httpx** — Async HTTP client for API calls
- **Transfermarkt API** (self-hosted via Docker) — Real-time player injury and trophy data
- **Docker** — Runs the Transfermarkt API locally
- **Claude Desktop** — MCP client + LLM interface

---

## Installation & Configuration

### 1. Clone the repository

```bash
git clone https://github.com/pablordriguez/laliga-injury-scout.git
cd laliga-injury-scout
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start the Transfermarkt API with Docker

This project uses a self-hosted instance of the [Transfermarkt API](https://github.com/felipeall/transfermarkt-api). No API key required.

```bash
# Clone and build the image (only once)
git clone https://github.com/felipeall/transfermarkt-api.git
cd transfermarkt-api
docker build -t transfermarkt-api .
cd ..

# Start the container
docker run -d -p 8000:8000 transfermarkt-api
```

Verify it works by opening: [http://localhost:8000/docs](http://localhost:8000/docs)

### 4. Configure Claude Desktop

Open your Claude Desktop config file:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Add the following block (replace the path with your actual project path):

```json
{
  "mcpServers": {
    "laliga-injury-scout": {
      "command": "python",
      "args": ["C:\\absolute\\path\\to\\laliga-injury-scout\\src\\server.py"]
    }
  }
}
```

### 5. Restart Claude Desktop

The tools icon should appear in the chat input. You are ready.

---

## Usage

Open Claude Desktop and ask naturally:

**Single player injury:**
```
Is Pedri injured?
What's Bellingham's injury status?
Is Mendy fit to play?
```

**Player trophies:**
```
What trophies has Modric won?
How many Champions Leagues has Ramos won?
```

**Full report (injuries + trophies):**
```
Give me the full report on Vinicius Junior
```

**Comparison:**
```
Who has been more injured this season, Bellingham or Valverde?
Compare the injury history of Pedri and Gavi
```

---

## Screenshots / Demo

![Single-Injury](image.png)
![Single-Injury](<image-1.png>)
![Team-Injury](<image-2.png>)
![Comparison between players](<image-3.png>)
![Comparison between players](<image-4.png>)
![Trophy query](<image-5.png>)
![Trophy query](image-6.png)
---

# Technical Decisions

### Why Transfermarkt over API-Football?
The initial version used API-Football but it returned injury history per fixture rather than actual current status — players who had already recovered were shown as injured. Transfermarkt provides accurate current injury data. It was deployed locally via Docker to avoid depending on an unreliable public instance.

### Why self-hosted Docker instead of the public fly.dev instance?
The public `transfermarkt-api.fly.dev` deployment is a community testing instance with aggressive rate limiting and frequent downtime. Running it locally via Docker guarantees availability and removes any request limits.

### Why Claude over GPT-4?
Claude Desktop has **native MCP support** out of the box. Using GPT-4 would require building a separate MCP-compatible client layer, adding unnecessary complexity to the project.

### Why FastMCP over the low-level MCP SDK?
FastMCP reduces boilerplate significantly. A tool is defined with a single `@mcp.tool()` decorator and a docstring, which FastMCP uses to auto-generate the tool schema. This keeps the code clean and readable.

### Why async httpx?
MCP servers handle requests from Claude in an async event loop. Using `async/await` with `httpx.AsyncClient` avoids blocking that loop during API calls, keeping the server responsive.

### Fallback behaviour
When the local Transfermarkt API is unavailable, Claude Desktop automatically combines the MCP tool result with a web search, producing a richer and more resilient response. This was an observed behaviour, not explicitly programmed.

### AI assistance
Parts of the HTTP client boilerplate and docstrings were drafted with Claude assistance and then adapted to fit the project structure. All tool logic, response formatting, and architecture decisions were made manually.

---

## Possible Improvements

1. **Injury severity classification**: Use an LLM call inside the tool to classify injuries as minor / moderate / serious based on the type and reason fields, estimating weeks out automatically.

2. **Persistent cache layer**: Add a SQLite cache to store recent API responses and avoid redundant Docker requests during repeated queries in the same session.

3. **Multi-league support**: Extend beyond La Liga to Premier League, Serie A, etc. by accepting a league parameter in the search tools.

4. **Telegram bot**: Wrap the same MCP tools in a Telegram bot so users can query injury status from their phone without opening Claude Desktop.

---

## Author(s)

- **Pablo Rodriguez Martin** — [pablordriguez](https://github.com/pablordriguez)

---

*Machine Learning 2 — Final Integrative Project*
