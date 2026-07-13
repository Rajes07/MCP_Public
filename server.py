"""
JSONPlaceholder MCP Server
--------------------------
A practice MCP server that wraps the public JSONPlaceholder REST API
(https://jsonplaceholder.typicode.com). Each MCP "tool" below maps to
one REST endpoint, which is the same pattern you'd use to wrap any
internal REST service:

    MCP tool  -->  HTTP call  -->  JSON response  -->  returned to the LLM

Run it directly for a quick manual test:
    python server.py

Or point Claude Desktop / Claude Code at it via the MCP config
(see README.md in this folder).
"""

from typing import Any
import requests
from mcp.server.fastmcp import FastMCP

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT_SECONDS = 10

# The name below ("jsonplaceholder") is how this server identifies itself
# to an MCP client.
mcp = FastMCP("jsonplaceholder")


def _get(path: str, params: dict | None = None) -> Any:
    """Shared GET helper with basic error handling."""
    resp = requests.get(f"{BASE_URL}{path}", params=params, timeout=TIMEOUT_SECONDS)
    resp.raise_for_status()
    return resp.json()


def _post(path: str, payload: dict) -> Any:
    """Shared POST helper with basic error handling."""
    resp = requests.post(f"{BASE_URL}{path}", json=payload, timeout=TIMEOUT_SECONDS)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def list_posts(limit: int = 10) -> list[dict]:
    """List blog posts.

    Args:
        limit: Maximum number of posts to return (default 10, API has 100 total).
    """
    posts = _get("/posts")
    return posts[: max(0, limit)]


@mcp.tool()
def get_post(post_id: int) -> dict:
    """Get a single post by its ID.

    Args:
        post_id: The numeric ID of the post (1-100).
    """
    return _get(f"/posts/{post_id}")


@mcp.tool()
def create_post(title: str, body: str, user_id: int) -> dict:
    """Create a new post.

    Note: JSONPlaceholder is a fake API and does not actually persist
    the new post server-side, but it echoes back a realistic response
    (including a new id), which is useful for testing write flows.

    Args:
        title: Title of the post.
        body: Body text of the post.
        user_id: ID of the user creating the post.
    """
    return _post("/posts", {"title": title, "body": body, "userId": user_id})


@mcp.tool()
def get_comments_for_post(post_id: int) -> list[dict]:
    """Get all comments left on a given post.

    Args:
        post_id: The numeric ID of the post (1-100).
    """
    return _get(f"/posts/{post_id}/comments")


@mcp.tool()
def get_user(user_id: int) -> dict:
    """Get details (name, email, address, company) for a user.

    Args:
        user_id: The numeric ID of the user (1-10).
    """
    return _get(f"/users/{user_id}")


@mcp.tool()
def list_users() -> list[dict]:
    """List all users on the service."""
    return _get("/users")


if __name__ == "__main__":
    # Default transport is stdio, which is what Claude Desktop/Code expect
    # when they launch this script as a subprocess.
    mcp.run()
