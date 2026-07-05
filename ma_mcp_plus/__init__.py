"""music-assistant-mcp-plus — a comprehensive MCP server for Music Assistant."""
__version__ = "0.1.0"

from .config import Config
from .client import MAClient, MAError
from .server import build

__all__ = ["Config", "MAClient", "MAError", "build", "__version__"]
