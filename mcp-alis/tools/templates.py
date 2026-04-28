"""Herramienta de generación de templates de código.

Proporciona plantillas de código para diferentes tipos de archivos.
"""

from typing import Optional


TEMPLATES = {
    "api-endpoint": {
        "python": '''from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class RequestModel(BaseModel):
    data: str


class ResponseModel(BaseModel):
    result: str
    status: str


@app.post("/api/v1/endpoint", response_model=ResponseModel)
async def handle_request(request: RequestModel) -> ResponseModel:
    """
    Descripción del endpoint.
    
    Args:
        request: Datos de entrada
    
    Returns:
        Respuesta con el resultado
    """
    try:
        # Tu lógica aquí
        result = process_data(request.data)
        return ResponseModel(result=result, status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def process_data(data: str) -> str:
    """Procesa los datos."""
    return f"Processed: {data}"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
''',
    },
    "class": {
        "python": '''class MyClass:
    """Descripción de la clase.
    
    Attributes:
        attribute1: Descripción del atributo.
    """
    
    def __init__(self, param1: str, param2: int = 0):
        """Inicializa la clase.
        
        Args:
            param1: Descripción del primer parámetro.
            param2: Descripción del segundo parámetro.
        """
        self.param1 = param1
        self.param2 = param2
        self._private_attr = None
    
    def method(self, arg: str) -> str:
        """Método de ejemplo.
        
        Args:
            arg: Argumento del método.
        
        Returns:
            Resultado del método.
        """
        return f"Result: {arg}"
    
    @property
    def computed_property(self) -> int:
        """Propiedad computada."""
        return self.param2 * 2
    
    def __str__(self) -> str:
        return f"MyClass(param1={self.param1}, param2={self.param2})"
''',
    },
    "function": {
        "python": '''def my_function(param1: str, param2: int, optional_param: bool = True) -> dict:
    """Descripción breve de la función.
    
    Descripción más detallada si es necesario.
    
    Args:
        param1: Descripción del primer parámetro.
        param2: Descripción del segundo parámetro.
        optional_param: Descripción del parámetro opcional.
    
    Returns:
        Diccionario con el resultado.
    
    Raises:
        ValueError: Si los parámetros son inválidos.
    
    Example:
        >>> result = my_function("test", 42)
        >>> print(result)
        {'status': 'success'}
    """
    if not param1:
        raise ValueError("param1 no puede estar vacío")
    
    result = {
        "status": "success",
        "param1": param1,
        "param2": param2,
        "optional_param": optional_param,
    }
    
    return result
''',
    },
    "test": {
        "python": '''import unittest
from my_module import my_function


class TestMyFunction(unittest.TestCase):
    """Tests para la función my_function."""
    
    def setUp(self):
        """Configuración previa a cada test."""
        self.test_data = "test_value"
    
    def test_basic_functionality(self):
        """Test de funcionalidad básica."""
        result = my_function(self.test_data, 1)
        self.assertEqual(result["status"], "success")
    
    def test_with_default_param(self):
        """Test con parámetro opcional."""
        result = my_function(self.test_data, 1, optional_param=False)
        self.assertFalse(result["optional_param"])
    
    def test_raises_error_on_empty_param(self):
        """Test que verifica que lanza error con parámetro vacío."""
        with self.assertRaises(ValueError):
            my_function("", 1)
    
    def test_edge_case_large_number(self):
        """Test con caso límite."""
        result = my_function(self.test_data, 999999)
        self.assertEqual(result["param2"], 999999)


if __name__ == "__main__":
    unittest.main()
''',
    },
    "async-function": {
        "python": '''import asyncio
from typing import Optional


async def async_fetch_data(url: str, timeout: int = 30) -> Optional[dict]:
    """Función asíncrona para obtener datos.
    
    Args:
        url: URL de la API.
        timeout: Timeout en segundos.
    
    Returns:
        Diccionario con los datos o None si falla.
    """
    try:
        import aiohttp
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=timeout) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"Error: status {response.status}")
                    return None
                    
    except asyncio.TimeoutError:
        print(f"Timeout al conectar con {url}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


async def main():
    """Función principal."""
    data = await async_fetch_data("https://api.example.com/data")
    if data:
        print(f"Datos recibidos: {data}")


if __name__ == "__main__":
    asyncio.run(main())
''',
    },
    "data-class": {
        "python": '''from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class DataClass:
    """Descripción del data class.
    
    Attributes:
        name: Nombre del elemento.
        value: Valor asociado.
        tags: Lista de etiquetas.
        created_at: Fecha de creación.
    """
    name: str
    value: int
    tags: List[str] = field(default_factory=list)
    metadata: Optional[dict] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Valida los datos después de la inicialización."""
        if not self.name:
            raise ValueError("name no puede estar vacío")
        if self.value < 0:
            raise ValueError("value debe ser positivo")
    
    def to_dict(self) -> dict:
        """Convierte a diccionario."""
        return {
            "name": self.name,
            "value": self.value,
            "tags": self.tags,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
        }
''',
    },
    "cli-command": {
        "python": '''#!/usr/bin/env python3
"""Descripción del script CLI.

Usage:
    python script.py <command> [options]
    python script.py --help
"""

import argparse
import sys
from typing import Optional


def setup_parser() -> argparse.ArgumentParser:
    """Configura el parser de argumentos."""
    parser = argparse.ArgumentParser(
        description="Descripción del comando CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python script.py run --input data.json
    python script.py list --limit 10
    python script.py --version
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Comandos disponibles")
    
    # Subcomando run
    run_parser = subparsers.add_parser("run", help="Ejecutar el proceso")
    run_parser.add_argument("-i", "--input", required=True, help="Archivo de entrada")
    run_parser.add_argument("-o", "--output", help="Archivo de salida")
    run_parser.add_argument("-v", "--verbose", action="store_true", help="Modo verbose")
    
    # Subcomando list
    list_parser = subparsers.add_parser("list", help="Listar elementos")
    list_parser.add_argument("--limit", type=int, default=10, help="Límite de resultados")
    
    return parser


def cmd_run(args) -> int:
    """Ejecuta el comando run."""
    print(f"Ejecutando con input: {args.input}")
    if args.output:
        print(f"Output: {args.output}")
    if args.verbose:
        print("Modo verbose activado")
    return 0


def cmd_list(args) -> int:
    """Ejecuta el comando list."""
    print(f"Listando hasta {args.limit} elementos")
    return 0


def main() -> int:
    """Punto de entrada principal."""
    parser = setup_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    commands = {
        "run": cmd_run,
        "list": cmd_list,
    }
    
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
''',
    },
}


def get_template(template_type: str, language: str = "python") -> str:
    """Genera una plantilla de código.
    
    Args:
        template_type: Tipo de template (api-endpoint, class, function, test, etc.)
        language: Lenguaje de programación
    
    Returns:
        Código del template
    """
    template_type = template_type.lower().replace(" ", "-")
    
    if template_type not in TEMPLATES:
        available = ", ".join(TEMPLATES.keys())
        return f"Template '{template_type}' no encontrado.\n\nTemplates disponibles:\n{available}"
    
    if language not in TEMPLATES[template_type]:
        available = ", ".join(TEMPLATES[template_type].keys())
        return f"Language '{language}' no disponible para '{template_type}'.\n\nLenguajes disponibles: {available}"
    
    code = TEMPLATES[template_type][language]
    return f"📝 **Template: {template_type}** ({language})\n\n```\n{code}\n```"


def list_templates() -> str:
    """Lista todos los templates disponibles."""
    result = ["📋 **Templates disponibles:**\n"]
    
    for template_name, languages in TEMPLATES.items():
        langs = ", ".join(languages.keys())
        result.append(f"  • **{template_name}** ({langs})")
    
    result.append("\nPara usar: `get_template('nombre-template')`")
    return "\n".join(result)