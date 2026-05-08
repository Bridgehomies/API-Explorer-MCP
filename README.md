# Free APIs MCP Connector

A Claude MCP server that gives access to 1500+ free APIs through 4 simple tools.

## Project Structure

```
free-apis-mcp/
├── main.py              # Entry point
├── app/
│   └── server.py        # MCP tools + server logic
├── apis.json            # API registry (add your 1500 APIs here)
├── .env.example         # API keys template
└── requirements.txt
```

## Setup

```bash
# 1. Clone / navigate to project
cd free-apis-mcp

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API keys
cp .env.example .env
# Edit .env and add any keys needed

# 5. Run the server
python main.py
```

Server will start at: `http://localhost:8000/sse`

## Connect to Claude.ai

1. Go to Claude.ai → Settings → Connectors
2. Click "Add Connector"
3. Enter URL: `http://localhost:8000/sse`
4. Done — Claude can now use all 4 tools

For remote/production, deploy to Railway, Render, or any VPS and use your public URL.

## Available Tools

| Tool | Description |
|------|-------------|
| `search_apis` | Search APIs by keyword or category |
| `list_categories` | See all available categories |
| `get_api_info` | Get full details + endpoints for an API |
| `call_api` | Actually fire the API and return results |

## Adding APIs to the Registry

Edit `apis.json` and add entries following this format:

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
- `api_key` — key passed as query param (set via .env or passed directly)
- `bearer` — Authorization header (extend `call_api` in server.py if needed)

## Example Usage (via Claude)

Once connected, just talk to Claude naturally:

- *"What's the weather in Lahore?"* → Claude calls openweathermap
- *"Tell me a programming joke"* → Claude calls jokeapi  
- *"Find books by Haruki Murakami"* → Claude calls open_library
- *"What APIs do you have for finance?"* → Claude calls search_apis

## Deployment (Production)

### Railway
```bash
railway init
railway up
```

### Render
- Connect your GitHub repo
- Set start command: `python main.py`
- Set env vars in Render dashboard

### VPS (manual)
```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```