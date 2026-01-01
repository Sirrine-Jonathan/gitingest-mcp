# gitingest-mcp

An MCP server that wraps [gitingest](https://gitingest.com) to allow LLMs to quickly learn about codebases.

## Features

- **Ingest Repository**: Fetches, summarizes, and formats a git repository for LLM consumption.
- **Caching**: Caches results to avoid re-fetching unchanged repositories (TTL/persistence based on url + args).

## Installation

```bash
pip install .
```

## Usage

### Run directly

```bash
# If using uv
uv run src/gitingest_mcp/server.py

# Or with python
python src/gitingest_mcp/server.py
```

### Configure in Claude Desktop / MCP Client

Add this to your MCP settings file:

```json
{
  "mcpServers": {
    "gitingest": {
      "command": "python",
      "args": ["/path/to/gitingest-mcp/src/gitingest_mcp/server.py"]
    }
  }
}
```

## Tools

- `ingest_repository`:
    - `url`: The git repository URL.
    - `max_file_size_kb`: Max file size (default 50KB).
    - `include_patterns`: Glob patterns to include.
    - `exclude_patterns`: Glob patterns to exclude.
    - `token`: GitHub token for private repos.
