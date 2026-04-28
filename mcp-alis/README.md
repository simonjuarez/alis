# MCP Alis - Asistente de Código Personalizado

Servidor MCP local con búsqueda semántica, revisión de código, generación de templates y ejecución de comandos.

## Características

- 🔍 **Búsqueda semántica** en tu documentación personal
- 📋 **Revisión automática de código** contra reglas de estilo
- 📝 **Generación de templates** de código
- ⚡ **Ejecución de comandos** locales seguros
- 📚 **Gestión de reglas** de código personalizables

## Requisitos

- Python 3.10+
- Ollama con Qwen3.5:9b descargado
- Conocimiento base en `./knowledge_base/`

## Instalación

```bash
cd mcp-alis
pip install -e .
```

O usa uv:
```bash
cd mcp-alis
uv sync
```

## Uso

### Iniciar servidor (modo stdio)

```bash
python server.py
```

### Iniciar servidor (modo HTTP)

```bash
python server.py --transport http --port 8080
```

## Configuración con OpenCode

Edita `~/.config/opencode/opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "ollama": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Qwen 3.5 Local",
      "options": {
        "baseURL": "http://localhost:11434/v1"
      },
      "models": {
        "qwen3.5:9b": {
          "limit": {
            "context": 32768,
            "output": 4096
          }
        }
      }
    }
  },
  "mcpServers": {
    "alis-mcp": {
      "command": "python",
      "args": ["/Users/ejuarez/Documents/todo-BB/alis/mcp-alis/server.py"]
    }
  }
}
```

## Herramientas Disponibles

| Herramienta | Descripción |
|-------------|-------------|
| `search_documents` | Busca en tu documentación |
| `list_documents` | Lista documentos disponibles |
| `review_code` | Revisa código contra reglas |
| `check_rule` | Consulta información de reglas |
| `list_rules` | Lista todas las reglas |
| `get_template` | Genera plantillas de código |
| `list_templates` | Lista templates disponibles |
| `run_command` | Ejecuta comandos locales |
| `list_allowed_commands` | Lista comandos permitidos |
| `read_file` | Lee archivos del sistema |

## Estructura del Proyecto

```
mcp-alis/
├── server.py              # Servidor MCP principal
├── pyproject.toml         # Dependencias
├── config/
│   └── settings.py       # Configuración
├── tools/
│   ├── search_docs.py    # Búsqueda semántica
│   ├── code_review.py    # Revisión de código
│   ├── templates.py      # Generación de templates
│   └── commands.py       # Comandos locales
└── rules/
    └── default_rules.py  # Reglas de código
```

## Personalización

### Agregar reglas de código

Edita `rules/default_rules.py`:

```python
CODING_RULES = {
    "naming": {
        "variables": "snake_case",
        "functions": "snake_case",
        "classes": "PascalCase",
    },
    # ... más reglas
}
```

### Agregar templates

Edita `tools/templates.py`:

```python
TEMPLATES = {
    "mi-template": {
        "python": '''def mi_funcion(): ...''',
    },
}
```

## Notas

- El servidor usa modo stdio por defecto (para OpenCode)
- Puedes usar modo HTTP para conectar desde otros clientes
- La base de conocimiento se comparte con el chat.py existente
- Los comandos permitidos están en `config/settings.py`