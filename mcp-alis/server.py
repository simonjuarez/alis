#!/usr/bin/env python3
"""
MCP Server Personal - Alis
==========================

Servidor MCP local con búsqueda semántica, revisión de código,
generación de templates y ejecución de comandos.

Usage:
    python server.py                          # Iniciar servidor
    python server.py --port 8080             # Puerto específico
    python server.py --help                   # Ver opciones
"""

import os
import sys
import argparse
import logging

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastmcp import FastMCP

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Crear servidor MCP
mcp = FastMCP(
    name="Alis MCP",
    version="0.2.0",
    instructions="""Eres Alis, un asistente de código personalizado.
    
Usa estas herramientas para ayudar al usuario:
- search_documents: Busca en tu documentación personal
- list_documents: Lista documentos disponibles
- review_code: Revisa código contra reglas de estilo
- check_rule: Consulta información sobre reglas específicas
- get_template: Genera plantillas de código
- list_templates: Lista templates disponibles
- run_command: Ejecuta comandos locales seguros
- list_allowed_commands: Lista comandos permitidos
- read_file: Lee archivos del sistema
- get_working_directory: Muestra directorio actual
- list_rules: Lista todas las reglas de código disponibles

El servidor usa Factory Pattern para registrar herramientas."""
)


# ==================== FACTORY PATTERN ====================

class ToolFactory:
    """Factory para crear herramientas MCP."""

    @staticmethod
    def create_search_tools(mcp: FastMCP):
        """Crea herramientas de búsqueda."""
        from tools.search_docs import search_documents, list_documents

        @mcp.tool()
        def search_documents_tool(query: str, top_k: int = 5) -> str:
            """Busca en tu documentación personal usando búsqueda semántica.
            
            Args:
                query: Tu pregunta o búsqueda
                top_k: Número de resultados (default 5)
            
            Returns:
                Resultados de la búsqueda con contexto
            """
            return search_documents(query, top_k)

        @mcp.tool()
        def list_documents_tool() -> str:
            """Lista los documentos disponibles en tu base de conocimiento."""
            return list_documents()

        return search_documents_tool, list_documents_tool

    @staticmethod
    def create_review_tools(mcp: FastMCP):
        """Crea herramientas de revisión."""
        from tools.code_review import review_code, check_rule
        from rules.default_rules import list_all_rules

        @mcp.tool()
        def review_code_tool(code: str, language: str = "python") -> str:
            """Revisa código contra reglas de estilo.
            
            Args:
                code: Código a revisar
                language: python, javascript, typescript, go, rust
            
            Returns:
                Reporte de revisión con problemas encontrados
            """
            return review_code(code, language)

        @mcp.tool()
        def check_rule_tool(rule_name: str) -> str:
            """Consulta información sobre una regla de código específica.
            
            Args:
                rule_name: Nombre de la regla (formato: categoria/nombre)
                          Ejemplos: naming/functions, structure/max_line_length
            """
            return check_rule(rule_name)

        @mcp.tool()
        def list_rules_tool() -> str:
            """Lista todas las reglas de código disponibles."""
            rules = list_all_rules()
            
            if not rules:
                return "No hay reglas definidas."
            
            result = ["📋 **Reglas de código disponibles:**\n"]
            
            current_category = None
            for rule in rules:
                if rule["category"] != current_category:
                    current_category = rule["category"]
                    result.append(f"\n### {current_category.replace('_', ' ').title()}")
                
                result.append(f"  • **{rule['name']}**: {rule['value']}")
            
            return "\n".join(result)

        return review_code_tool, check_rule_tool, list_rules_tool

    @staticmethod
    def create_template_tools(mcp: FastMCP):
        """Crea herramientas de templates."""
        from tools.templates import get_template, list_templates

        @mcp.tool()
        def get_template_tool(template_type: str, language: str = "python") -> str:
            """Genera una plantilla de código.
            
            Args:
                template_type: Tipo de template
                              Opciones: api-endpoint, class, function, test, 
                                       async-function, data-class, cli-command
                language: python, javascript, typescript (default: python)
            
            Returns:
                Código del template
            """
            return get_template(template_type, language)

        @mcp.tool()
        def list_templates_tool() -> str:
            """Lista todos los templates de código disponibles."""
            return list_templates()

        return get_template_tool, list_templates_tool

    @staticmethod
    def create_command_tools(mcp: FastMCP):
        """Crea herramientas de comandos."""
        from tools.commands import run_command, list_allowed_commands
        from tools.commands import get_working_directory, read_file

        @mcp.tool()
        def run_command_tool(command: str, cwd: str = None) -> str:
            """Ejecuta un comando en tu sistema local.
            
            Args:
                command: Comando a ejecutar
                cwd: Directorio de trabajo opcional
            
            Returns:
                Resultado del comando
            """
            return run_command(command, cwd)

        @mcp.tool()
        def list_allowed_commands_tool() -> str:
            """Lista los comandos permitidos en tu sistema."""
            return list_allowed_commands()

        @mcp.tool()
        def get_working_directory_tool() -> str:
            """Muestra el directorio de trabajo actual."""
            return get_working_directory()

        @mcp.tool()
        def read_file_tool(file_path: str, max_lines: int = 100) -> str:
            """Lee un archivo del sistema local.
            
            Args:
                file_path: Ruta al archivo a leer
                max_lines: Máximo de líneas a mostrar (default 100)
            
            Returns:
                Contenido del archivo
            """
            return read_file(file_path, max_lines)

        return (
            run_command_tool,
            list_allowed_commands_tool,
            get_working_directory_tool,
            read_file_tool,
        )

    @classmethod
    def register_all_tools(cls, mcp: FastMCP):
        """Registra todas las herramientas en el servidor MCP."""
        cls.create_search_tools(mcp)
        cls.create_review_tools(mcp)
        cls.create_template_tools(mcp)
        cls.create_command_tools(mcp)


# ==================== MAIN ====================

def main():
    """Punto de entrada principal."""
    parser = argparse.ArgumentParser(
        description="MCP Server Personal - Alis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000,
        help="Puerto para el servidor HTTP (default: 8000)"
    )
    
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host para el servidor (default: 127.0.0.1)"
    )
    
    parser.add_argument(
        "--transport",
        type=str,
        choices=["stdio", "http"],
        default="stdio",
        help="Transporte a usar (default: stdio)"
    )
    
    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Nivel de logging"
    )
    
    args = parser.parse_args()
    
    # Configurar logging
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    logger.info("🚀 Iniciando Alis MCP Server...")
    logger.info(f"   Nombre: {mcp.name}")
    logger.info(f"   Versión: {mcp.version}")
    logger.info(f"   Transporte: {args.transport}")
    
    # Registrar todas las herramientas con Factory
    ToolFactory.register_all_tools(mcp)
    
    if args.transport == "http":
        logger.info(f"   Escuchando en: http://{args.host}:{args.port}")
        mcp.run(transport="http", host=args.host, port=args.port)
    else:
        logger.info("   Modo: stdio (conectar desde cliente MCP)")
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()