from mcp.server.fastmcp import FastMCP
from gitingest import ingest
import os
import json
import hashlib
from pathlib import Path
from typing import Optional

# Try to import PatternType, fallback to strings if not found (though it should be there)
try:
    from gitingest.schemas import PatternType
except ImportError:
    PatternType = None

# Initialize FastMCP
mcp = FastMCP("gitingest")

# Cache setup
# We use a user-local cache directory or a temp dir if that fails
try:
    CACHE_DIR = Path(os.path.expanduser("~/.gitingest-mcp-cache"))
    CACHE_DIR.mkdir(exist_ok=True)
except Exception:
    CACHE_DIR = Path(".cache")
    CACHE_DIR.mkdir(exist_ok=True)

def get_cache_key(url, **kwargs):
    # simple hash of arguments
    s = f"{url}{json.dumps(kwargs, sort_keys=True)}"
    return hashlib.md5(s.encode()).hexdigest()

@mcp.tool()
def ingest_repository(
    url: str,
    max_file_size_kb: int = 50,
    exclude_patterns: Optional[str] = None,
    include_patterns: Optional[str] = None,
    token: Optional[str] = None
) -> str:
    """
    Ingests a git repository and returns a formatted text summary, tree, and content.
    Useful for learning a codebase quickly.
    
    Args:
        url: URL of the git repository (e.g., https://github.com/user/repo).
        max_file_size_kb: Maximum file size to include in KB.
        exclude_patterns: Comma-separated patterns to exclude (e.g., "*.log,*.tmp").
        include_patterns: Comma-separated patterns to include.
        token: GitHub Personal Access Token for private repos.
    """
    # Caching logic
    cache_key = get_cache_key(url, max=max_file_size_kb, exc=exclude_patterns, inc=include_patterns)
    cache_file = CACHE_DIR / f"{cache_key}.json"
    
    if cache_file.exists():
        try:
            with open(cache_file, "r") as f:
                data = json.load(f)
            # Return cached result
            return f"(Cached Result)\n{data['result']}"
        except Exception:
            pass # ignore cache errors and re-fetch

    # Prepare arguments for gitingest
    kwargs = {
        "max_file_size": max_file_size_kb,
    }
    
    if token:
        kwargs["token"] = token
    
    # Handle patterns
    # Prioritize include over exclude if both are present (common logic, or user should specify one)
    if include_patterns:
        kwargs["pattern_type"] = "include" 
        if PatternType:
             kwargs["pattern_type"] = PatternType.include
        kwargs["pattern"] = include_patterns
    elif exclude_patterns:
        kwargs["pattern_type"] = "exclude"
        if PatternType:
             kwargs["pattern_type"] = PatternType.exclude
        kwargs["pattern"] = exclude_patterns
        
    try:
        # Call gitingest
        summary, tree, content = ingest(url, **kwargs)
        
        full_result = f"Summary:\n{summary}\n\nTree:\n{tree}\n\nContent:\n{content}"
        
        # Save to cache
        try:
            with open(cache_file, "w") as f:
                json.dump({"result": full_result}, f)
        except Exception:
            pass # Non-critical if cache write fails
            
        return full_result
    except Exception as e:
        return f"Error ingesting repository: {str(e)}"

if __name__ == "__main__":
    mcp.run()
