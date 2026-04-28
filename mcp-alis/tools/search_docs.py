"""Herramienta de búsqueda semántica en documentación personal.

Este módulo proporciona búsqueda en la base de conocimiento del usuario
usando embeddings y ChromaDB con Ollama como LLM local.
"""

import os
import logging
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from threading import Lock

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.ollama import Ollama
import chromadb

import config.settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SearchSettings:
    """Settings para búsqueda semántica."""
    DEFAULT_TOP_K: int = 5
    MAX_SOURCE_CHARS: int = 500
    TIMEOUT_SECONDS: int = 60


class SearchService:
    """Singleton para gestionar recursos de búsqueda.
    
    thread-safe usando doble check locking.
    """
    _instance = None
    _lock = Lock()
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        with self._lock:
            if not SearchService._initialized:
                self._index = None
                self._embedding_model = None
                self._llm = None
                SearchService._initialized = True

    def _get_embeddings(self):
        if self._embedding_model is None:
            self._embedding_model = HuggingFaceEmbedding(
                model_name=config.settings.EMBED_MODEL_NAME
            )
        return self._embedding_model

    def _get_llm(self):
        if self._llm is None:
            self._llm = Ollama(
                model=config.settings.LLM_MODEL_NAME,
                base_url=config.settings.LLM_BASE_URL,
                request_timeout=config.settings.LLM_REQUEST_TIMEOUT,
                context_window=config.settings.LLM_NUM_CTX,
            )
        return self._llm

    def _get_index(self):
        if self._index is not None:
            return self._index

        try:
            embeddings = self._get_embeddings()

            db_path = config.settings.VECTOR_DB_PATH
            os.makedirs(db_path, exist_ok=True)

            client = chromadb.PersistentClient(path=db_path)
            chroma_collection = client.get_or_create_collection("alis_mcp_rag")

            vector_store = ChromaVectorStore(chroma_collection=chroma_collection)

            kb_path = config.settings.KNOWLEDGE_BASE_PATH

            if os.path.exists(kb_path) and os.listdir(kb_path):
                reader = SimpleDirectoryReader(
                    input_dir=kb_path,
                    recursive=True,
                    required_exts=[
                        ".md", ".txt", ".py", ".js", ".ts", ".json", ".yaml", ".yml",
                    ],
                )
                documents = reader.load_data()

                if documents:
                    self._index = VectorStoreIndex.from_documents(
                        documents, vector_store=vector_store, embed_model=embeddings
                    )
                    logger.info(f"Índice créé con {len(documents)} documentos")
                else:
                    self._index = VectorStoreIndex.from_documents([], vector_store=vector_store)
            else:
                self._index = VectorStoreIndex.from_documents([], vector_store=vector_store)

        except Exception as e:
            logger.error(f"Error al créer índice: {e}")
            self._index = None

        return self._index

    def search(self, query: str, top_k: int = 5) -> str:
        if not query or not query.strip():
            return "Error: La consulta no puede estar vacía."

        index = self._get_index()

        if index is None:
            return "Error: No se pudo inicializar el índice de búsqueda."

        try:
            llm = self._get_llm()
            Settings.llm = llm
            
            query_engine = index.as_query_engine(
                similarity_top_k=top_k,
                llm=llm,
                response_mode="compact"
            )
            response = query_engine.query(query)

            if not response.source_nodes:
                return f"No encontré información relevante para: '{query}'\n\n"

            results = []
            results.append(f"📚 Resultados para: '{query}'\n")
            results.append(f"\n{response.response}\n")
            results.append(f"\n--- Fuentes ---")

            settings = SearchSettings()
            for i, node in enumerate(response.source_nodes, 1):
                content = node.get_content()
                max_chars = settings.MAX_SOURCE_CHARS
                results.append(f"\n[{i}] {content[:max_chars]}...")

            return "\n".join(results)

        except Exception as e:
            return f"Error durante la búsqueda: {str(e)}"

    def list_docs(self) -> str:
        kb_path = config.settings.KNOWLEDGE_BASE_PATH

        if not os.path.exists(kb_path):
            return "La carpeta de conocimiento no existe."

        files = []
        for root, _, filenames in os.walk(kb_path):
            for f in filenames:
                if f.endswith((".md", ".txt", ".py", ".js", ".ts", ".json", ".yaml", ".yml")):
                    rel_path = os.path.relpath(os.path.join(root, f), kb_path)
                    files.append(rel_path)

        if not files:
            return "No hay documentos en la base de conocimiento.\n\n"

        return "📁 Documentos disponibles:\n" + "\n".join(f"  - {f}" for f in sorted(files))


_search_service = SearchService()


def search_documents(query: str, top_k: int = 5) -> str:
    """Busca en tu documentación personal usando búsqueda semántica.

    Args:
        query: Tu pregunta o búsqueda
        top_k: Número de resultados (default 5)

    Returns:
        Resultados de la búsqueda con contexto
    """
    return _search_service.search(query, top_k)


def list_documents() -> str:
    """Lista los documentos disponibles en la base de conocimiento."""
    return _search_service.list_docs()
