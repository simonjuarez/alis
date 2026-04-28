# Alis MCP Server

> Servidor MCP personal con búsqueda semántica, revisión de código y generación de código.

[English](./README.md) | [Español](./README.es.md)

## ¿Qué es Alis?

Alis es un servidor MCP (Model Context Protocol) que proporciona herramientas de desarrollo local con IA. Usa un LLM local (Ollama) para búsquedas semánticas en tu documentación personal.

## Características

- 🔍 **Búsqueda Semántica** - Busca en tu documentación usando embeddings + ChromaDB
- ✅ **Revisión de Código** - Analiza código contra reglas configurables  
- 📝 **Generación de Templates** - Plantillas para API, clases, funciones, tests
- 🛡️ **Ejecución de Comandos** - Comandos locales seguros con lista blanca
- 🎨 **Patrones de Diseño** - Implementa Singleton, Factory, Facade, Strategy, Value Objects

## Instalación

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/alis.git
cd alis

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -e .

# O usar uv
uv sync
```

## Configuración

Crea un archivo `.env`:

```bash
# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3.5:9b

# Embeddings
EMBED_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

# Rutas
KNOWLEDGE_BASE_PATH=./knowledge_base
VECTOR_DB_PATH=./vector_db
```

## Uso

### Servidor MCP (stdio)

```bash
python mcp-alis/server.py
```

### Servidor HTTP

```bash
python mcp-alis/server.py --transport http --port 8080
```

### Con OpenCode

Edita `~/.config/opencode/opencode.json`:

```json
{
  "mcpServers": {
    "alis-mcp": {
      "command": "python",
      "args": ["/ruta/a/alis/mcp-alis/server.py"]
    }
  }
}
```

## Herramientas Disponibles

| Herramienta | Descripción |
|------------|-------------|
| `search_documents` | Búsqueda semántica en documentación |
| `list_documents` | Lista documentos disponibles |
| `review_code` | Revisa código contra reglas |
| `check_rule` | Consulta información de reglas |
| `get_template` | Genera plantillas de código |
| `run_command` | Ejecuta comandos seguros |
| `read_file` | Lee archivos del sistema |

## Estructura del Proyecto

```
alis/
├── mcp-alis/
│   ├── server.py           # Servidor MCP
│   ├── config/           # Configuración
│   ├── tools/            # Herramientas
│   │   ├── search_docs.py
│   │   ├── code_review.py
│   │   ├── templates.py
│   │   └── commands.py
│   └── rules/            # Reglas de código
├── knowledge_base/       # Documentación (agrega la tuya)
├── scripts/            # Scripts auxiliares
└── docs/              # Documentación
```

## Patrones Implementados

- **Singleton** - `SearchService` para recursos globales
- **Factory** - `ToolFactory` para crear herramientas MCP
- **Facade** - `CodeReviewFacade` para simplificar API
- **Strategy** - `CommandSecurity` con múltiples estrategias
- **Value Objects** - `CodeRule`, `CommandResult`, etc.

## Personalización

### Agregar Reglas

Edita `mcp-alis/rules/default_rules.py`:

```python
CODING_RULES = {
    "naming": {
        "variables": "snake_case",
        "functions": "snake_case",
        "classes": "PascalCase",
    },
    "structure": {
        "max_line_length": 100,
        "max_function_lines": 50,
    },
}
```

### Agregar Templates

Edita `mcp-alis/tools/templates.py` en el diccionario `TEMPLATES`.

### Agregar Comandos Permitidos

Edita `mcp-alis/config/settings.py` en `ALLOWED_COMMANDS`.

## Requisitos

- Python 3.10+
- Ollama con modelo descargado
- (Opcional) GPU para embeddings

##-tech Stack

- [FastMCP](https://github.com/jlowin/fastmcp) - Framework MCP
- [LlamaIndex](https://github.com/run-llama/llama_index) - RAG
- [ChromaDB](https://github.com/chroma-core/chroma) - Vector store
- [Ollama](https://github.com/ollama/ollama) - LLM local

## Licencia

MIT License - ver [LICENSE](./LICENSE)

## Contribuir

1. Fork el proyecto
2. Crea tu rama (`git checkout -b feature/nueva`)
3. Commitea tus cambios (`git commit -am 'Agrega nueva herramienta'`)
4. Push a la rama (`git push origin feature/nueva`)
5. Abre un Pull Request