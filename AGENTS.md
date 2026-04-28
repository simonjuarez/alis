# AGENTS.md - alis

## Quick Commands

```bash
# MCP server (stdio for OpenCode)
python mcp-alis/server.py

# MCP server (HTTP)
python mcp-alis/server.py --transport http --port 8080

# Chat web (RAG + Gradio)
python scripts/chat.py

# Add docs to knowledge base
python scripts/ingest.py <url>

# Install deps
cd mcp-alis && uv sync
```

## Prerequisites

- Ollama running with `qwen3.5:9b` model
- Set context: `ollama run qwen3.5:9b /set parameter num_ctx 32768`

## Architecture

- `mcp-alis/`: MCP server (FastMCP) - tools: search, review, templates, commands
- `scripts/chat.py`: Gradio web interface - shares vector_db with MCP
- `scripts/ingest.py`: Web scraper to knowledge_base
- `knowledge_base/`: Markdown docs (semantic search)
- `vector_db/`: ChromaDB (shared by MCP and chat.py)

## Customization

- Allowed commands: `mcp-alis/config/settings.py:13`
- Code rules: `mcp-alis/rules/default_rules.py`
- Templates: `mcp-alis/tools/templates.py`

## OpenCode Config

Already configured in `~/.config/opencode/opencode.json`:
- Provider: Ollama (qwen3.5:9b)
- MCP: alis-mcp
