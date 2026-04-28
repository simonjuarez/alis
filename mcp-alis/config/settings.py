import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALIS_DIR = os.path.join(PARENT_DIR, "..")

# Rutas - pueden sobrescribirse con env vars
KNOWLEDGE_BASE_PATH = os.path.abspath(
    os.environ.get("ALIS_KNOWLEDGE_PATH", os.path.join(ALIS_DIR, "knowledge_base"))
)
VECTOR_DB_PATH = os.path.abspath(
    os.environ.get("ALIS_VECTOR_DB_PATH", os.path.join(ALIS_DIR, "vector_db"))
)

# Modelos - Ollama
EMBED_MODEL_NAME = os.environ.get("ALIS_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
LLM_MODEL_NAME = os.environ.get("ALIS_LLM_MODEL", "qwen3.5:9b")
LLM_BASE_URL = os.environ.get("ALIS_OLLAMA_URL", "http://localhost:11434")
LLM_REQUEST_TIMEOUT = float(os.environ.get("ALIS_LLM_TIMEOUT", "300.0"))
LLM_NUM_CTX = int(os.environ.get("ALIS_LLM_CTX", "8192"))

# Límites
MAX_LINE_LENGTH = int(os.environ.get("ALIS_MAX_LINE_LENGTH", "100"))
MAX_FUNCTION_LINES = int(os.environ.get("ALIS_MAX_FUNCTION_LINES", "50"))

# Comandos permitidos (lista blanca)
ALLOWED_COMMANDS = [
    "git",
    "npm",
    "python",
    "python3",
    "pip",
    "uv",
    "docker",
    "curl",
    "ls",
    "cat",
    "echo",
    "mkdir",
    "touch",
    "rm",
]

# Extensiones permitidas para lectura
ALLOWED_EXTENSIONS = [
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".go",
    ".rs",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
]