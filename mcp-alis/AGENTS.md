# AGENTS.md - mcp-alis

## Proyecto

MCP Server local para asistente de código personalizado. Usa Qwen3.5:9b via Ollama.

## Estructura

```
mcp-alis/
├── server.py              # Entrada principal
├── pyproject.toml         # Dependencias
├── config/settings.py     # Configuración centralizada
├── tools/                 # Herramientas MCP
│   ├── search_docs.py    # Búsqueda semántica (usa knowledge_base + vector_db)
│   ├── code_review.py    # Revisión de código
│   ├── templates.py      # Generación de templates
│   └── commands.py      # Comandos locales seguros
└── rules/
    └── default_rules.py  # Reglas de código (editables)
```

## Commands

### Instalar dependencias
```bash
cd mcp-alis
uv sync
```

### Iniciar servidor (stdio - para OpenCode)
```bash
python mcp-alis/server.py
```

### Iniciar servidor (HTTP - para otros clientes)
```bash
python mcp-alis/server.py --transport http --port 8080
```

## Configuración OpenCode

Editar `~/.config/opencode/opencode.json`:

```json
{
  "mcpServers": {
    "alis-mcp": {
      "command": "python",
      "args": ["/Users/ejuarez/Documents/todo-BB/alis/mcp-alis/server.py"]
    }
  }
}
```

## Prerequisitos

- Ollama corriendo con modelo qwen3.5:9b descargado
- Contexto configurado: `ollama run qwen3.5:9b /set parameter num_ctx 32768`
- Base de conocimiento en `./knowledge_base/`

## Personalización

- Reglas: `mcp-alis/rules/default_rules.py`
- Templates: `mcp-alis/tools/templates.py`
- Comandos permitidos: `mcp-alis/config/settings.py`