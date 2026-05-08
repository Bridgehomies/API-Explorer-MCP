# [API-Explorer-MCP](https://github.com/Bridgehomies/API-Explorer-MCP)

A Claude MCP connector that gives access to 1500+ free APIs through 4 simple tools.

> **API data sourced from [public-apis/public-apis](https://github.com/public-apis/public-apis/blob/master/README.md)** — a community-maintained collection of free APIs for use in software and web development. All credit for API curation goes to the contributors of that project.

---

## Project Structure

```
API-Explorer-MCP/
├── main.py              # Entry point
├── app/
│   └── server.py        # MCP tools + server logic
├── apis.json            # API registry (1500+ APIs)
├── .env.example         # API keys template
└── requirements.txt
```

---

## Setup

### Prerequisites
- Python 3.10+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) — fast Python package manager

### Install uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Run the server

```bash
# 1. Clone the repo
git clone https://github.com/Bridgehomies/API-Explorer-MCP.git
cd API-Explorer-MCP

# 2. Create virtual environment and install dependencies
uv venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt

# 3. Set up API keys
cp .env.example .env
# Edit .env and add any keys needed for auth-required APIs

# 4. Start the server
python main.py
```

Server will start at: `http://localhost:8000/sse`

---

## Connect to Claude.ai

1. Go to **Claude.ai → Settings → Connectors**
2. Click **Add Connector**
3. Enter URL: `http://localhost:8000/sse`
4. Done — Claude can now call all 4 tools

For remote access, deploy to Railway, Render, or any VPS and use your public URL.

---

## Available Tools

| Tool | Description |
|------|-------------|
| `search_apis` | Search APIs by keyword or category |
| `list_categories` | See all available categories |
| `get_api_info` | Get full details + endpoints for a specific API |
| `call_api` | Fire the API and return live results |

---

## Example Usage

Once connected, just talk to Claude naturally:

- *"What's the weather in Lahore?"* → calls openweathermap
- *"Tell me a programming joke"* → calls jokeapi
- *"Find books by Haruki Murakami"* → calls open_library
- *"What APIs do you have for finance?"* → calls search_apis

---

## Adding APIs to the Registry

Edit `apis.json` and add entries in this format:

```json
{
  "name": "unique_api_name",
  "description": "What this API does (Claude reads this to decide when to use it)",
  "category": "weather|fun|utilities|finance|etc",
  "base_url": "https://api.example.com",
  "auth_type": "none|api_key|bearer",
  "auth_param": "api_key",
  "endpoints": [
    {
      "name": "endpoint_name",
      "path": "/v1/some/path",
      "method": "GET",
      "description": "What this endpoint does",
      "params": ["param1", "param2"]
    }
  ]
}
```

### Auth types supported

- `none` — no auth needed (most free APIs)
- `api_key` — key passed as a query param (set via `.env` or passed directly)
- `bearer` — Authorization header (extend `call_api` in `server.py` if needed)

---

## Deployment

### Railway
```bash
railway init
railway up
```

### Render
- Connect your GitHub repo
- Set start command: `python main.py`
- Add env vars in the Render dashboard

### VPS
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
python main.py
```

---

## Credits

- All API data sourced from **[public-apis/public-apis](https://github.com/public-apis/public-apis/blob/master/README.md)** — maintained by the open source community.
- Built by **[Bridge Homies](https://github.com/Bridgehomies)** — a software development and ML agency based in Lahore, Pakistan.