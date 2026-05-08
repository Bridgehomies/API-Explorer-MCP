from app.server import mcp

if __name__ == "__main__":
    # SSE transport = hosted server Claude can connect to remotely
    mcp.run(transport="sse")