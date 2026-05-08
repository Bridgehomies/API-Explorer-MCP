import json
import os
import httpx
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# ─── Load API registry ────────────────────────────────────────────────────────
REGISTRY_PATH = Path(__file__).parent.parent / "apis.json"

with open(REGISTRY_PATH, "r") as f:
    API_REGISTRY: list[dict] = json.load(f)

# Build a quick lookup dict by name
API_MAP: dict[str, dict] = {api["name"]: api for api in API_REGISTRY}

# ─── Create MCP server ────────────────────────────────────────────────────────
mcp = FastMCP("Free APIs Hub")


# ─── Tool 1: Search APIs ──────────────────────────────────────────────────────
@mcp.tool()
def search_apis(query: str, category: str = "") -> str:
    """
    Search the registry of 1500+ free APIs by keyword or category.
    Returns matching APIs with their name, description, and available endpoints.

    Args:
        query: Keyword to search (e.g. 'weather', 'books', 'jokes')
        category: Optional category filter (e.g. 'weather', 'fun', 'utilities', 'geography', 'books')
    """
    query_lower = query.lower()
    category_lower = category.lower()

    results = []
    for api in API_REGISTRY:
        name_match = query_lower in api["name"].lower()
        desc_match = query_lower in api["description"].lower()
        cat_match = category_lower in api.get("category", "").lower() if category_lower else True

        if (name_match or desc_match) and cat_match:
            endpoints = [
                f"  - {ep['name']}: {ep['description']}"
                for ep in api.get("endpoints", [])
            ]
            results.append(
                f"**{api['name']}** ({api.get('category', 'general')})\n"
                f"  {api['description']}\n"
                f"  Auth: {api.get('auth_type', 'none')}\n"
                f"  Endpoints:\n" + "\n".join(endpoints)
            )

    if not results:
        available_categories = list(set(a.get("category", "") for a in API_REGISTRY))
        return (
            f"No APIs found for query='{query}' category='{category}'.\n"
            f"Available categories: {', '.join(available_categories)}"
        )

    return f"Found {len(results)} API(s):\n\n" + "\n\n".join(results)


# ─── Tool 2: List all categories ─────────────────────────────────────────────
@mcp.tool()
def list_categories() -> str:
    """
    List all available API categories in the registry.
    Use this to discover what types of APIs are available before searching.
    """
    from collections import Counter
    cats = Counter(api.get("category", "general") for api in API_REGISTRY)
    lines = [f"  - {cat}: {count} API(s)" for cat, count in sorted(cats.items())]
    return f"Available categories ({len(cats)} total):\n" + "\n".join(lines)


# ─── Tool 3: Call an API ──────────────────────────────────────────────────────
@mcp.tool()
def call_api(
    api_name: str,
    endpoint_name: str,
    params: dict = {},
    path_params: dict = {},
    api_key: str = ""
) -> str:
    """
    Call any API from the registry and return the response.

    Args:
        api_name: Name of the API (e.g. 'openweathermap', 'restcountries')
        endpoint_name: Name of the endpoint to call (e.g. 'current_weather', 'by_name')
        params: Query parameters as a dict (e.g. {"q": "London", "units": "metric"})
        path_params: Path parameters to substitute in URL (e.g. {"name": "Pakistan", "ip": "8.8.8.8"})
        api_key: API key if required (for auth_type: api_key)
    """
    # Lookup API
    api = API_MAP.get(api_name)
    if not api:
        available = ", ".join(API_MAP.keys())
        return f"API '{api_name}' not found. Available: {available}"

    # Lookup endpoint
    endpoint = next((ep for ep in api.get("endpoints", []) if ep["name"] == endpoint_name), None)
    if not endpoint:
        available_eps = [ep["name"] for ep in api.get("endpoints", [])]
        return f"Endpoint '{endpoint_name}' not found in '{api_name}'. Available: {available_eps}"

    # Build URL
    path = endpoint["path"]
    for key, val in path_params.items():
        path = path.replace(f"{{{key}}}", str(val))

    url = api["base_url"].rstrip("/") + path

    # Handle auth
    if api.get("auth_type") == "api_key":
        auth_param = api.get("auth_param", "api_key")
        # Use provided key or fall back to env variable
        key_value = api_key or os.getenv(f"{api_name.upper()}_API_KEY", "")
        if key_value:
            params[auth_param] = key_value

    # Make the HTTP request
    try:
        with httpx.Client(timeout=15.0) as client:
            method = endpoint.get("method", "GET").upper()
            if method == "GET":
                response = client.get(url, params=params)
            elif method == "POST":
                response = client.post(url, json=params)
            else:
                response = client.request(method, url, params=params)

            response.raise_for_status()

            # Try to return pretty JSON, fallback to text
            try:
                data = response.json()
                return json.dumps(data, indent=2, ensure_ascii=False)
            except Exception:
                return response.text

    except httpx.HTTPStatusError as e:
        return f"HTTP Error {e.response.status_code}: {e.response.text}"
    except httpx.RequestError as e:
        return f"Request failed: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


# ─── Tool 4: Get API details ──────────────────────────────────────────────────
@mcp.tool()
def get_api_info(api_name: str) -> str:
    """
    Get full details about a specific API including all endpoints and required parameters.

    Args:
        api_name: Name of the API (e.g. 'openweathermap')
    """
    api = API_MAP.get(api_name)
    if not api:
        return f"API '{api_name}' not found. Use search_apis() to find available APIs."

    lines = [
        f"**{api['name']}**",
        f"Description: {api['description']}",
        f"Category: {api.get('category', 'general')}",
        f"Base URL: {api['base_url']}",
        f"Auth type: {api.get('auth_type', 'none')}",
        "",
        "Endpoints:",
    ]
    for ep in api.get("endpoints", []):
        lines.append(f"  [{ep['method']}] {ep['name']}")
        lines.append(f"    Path: {ep['path']}")
        lines.append(f"    Description: {ep['description']}")
        if ep.get("params"):
            lines.append(f"    Params: {', '.join(ep['params'])}")
        lines.append("")

    return "\n".join(lines)