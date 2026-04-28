"""Herramienta para executar comandos locales.

Ejecuta comandos seguros usando Value Objects y Patron Strategy.
"""

import subprocess
import os
import re
import logging
from typing import Optional
from enum import Enum
from dataclasses import dataclass
from abc import ABC, abstractmethod

from config import settings

logger = logging.getLogger(__name__)


class SeverityCommand(Enum):
    ERROR = "error"
    WARNING = "warning"
    SUCCESS = "success"


@dataclass(frozen=True)
class CommandResult:
    """Value Object para resultado de comando."""
    stdout: str
    stderr: str
    returncode: int
    success: bool
    message: str

    def to_string(self) -> str:
        output = []

        if self.stdout:
            output.append(self.stdout[:5000])

        if self.stderr:
            output.append(f"⚠️ Stderr:\n{self.stderr[:2000]}")

        if not self.success:
            output.append(f"\n❌ Exit code: {self.returncode}")
        else:
            output.append(f"\n✅ Success (exit code: 0)")

        return "\n".join(output)


class CommandSecurity(ABC):
    """Interface para estrategia de seguridad de comandos."""

    @abstractmethod
    def is_safe(self, command: str) -> tuple[bool, str]:
        pass


class WhitelistCommandSecurity(CommandSecurity):
    """Estrategia de seguridad con lista blanca."""

    def __init__(self, allowed_commands: list):
        self._allowed = set(allowed_commands)

    def is_safe(self, command: str) -> tuple[bool, str]:
        command_lower = command.lower().strip()
        
        if not command_lower:
            return False, "Comando vacío"

        parts = command_lower.split()
        base_cmd = parts[0]

        if base_cmd.startswith('/'):
            return True, "Ruta absoluta"

        if base_cmd not in self._allowed:
            return False, f"Comando '{base_cmd}' no está en la lista de comandos permitidos"

        return True, "Comando permitido"


class BlockedPatternSecurity(CommandSecurity):
    """Estrategia que bloquea patrones peligrosos."""

    BLOCKED_PATTERNS = [
        r'rm\s+-rf\s+/',
        r':\(\)',
        r'curl.*\|\s*sh',
        r'wget.*\|\s*sh',
        r'sudo\s+rm',
        r'sudo\s+mkfs',
        r'dd\s+if=.*of=/dev/',
        r'>\s*/dev/',
        r'chmod\s+777\s+/',
        r'chmod\s+-R\s+777',
    ]

    def is_safe(self, command: str) -> tuple[bool, str]:
        command_lower = command.lower().strip()

        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, command_lower):
                return False, f"Comando bloqueado por seguridad: patrón '{pattern}'"

        return True, "Patrón no bloqueado"


class CompositeCommandSecurity(CommandSecurity):
    """Composite de estrategias de seguridad."""

    def __init__(self, strategies: list):
        self._strategies = strategies

    def is_safe(self, command: str) -> tuple[bool, str]:
        for strategy in self._strategies:
            is_safe, reason = strategy.is_safe(command)
            if not is_safe:
                return False, reason
        return True, "Todas las validaciones pasaron"


@dataclass(frozen=True)
class FileReadRequest:
    """Value Object para solicitud de lectura."""
    file_path: str
    max_lines: int

    @property
    def extension(self) -> str:
        return os.path.splitext(self.file_path)[1]


@dataclass(frozen=True)
class FileReadResult:
    """Value Object para resultado de lectura."""
    content: str
    lines_read: int
    truncated: bool


ALLOWED_EXTENSIONS = settings.ALLOWED_EXTENSIONS
_default_security = CompositeCommandSecurity([
    BlockedPatternSecurity(),
    WhitelistCommandSecurity(settings.ALLOWED_COMMANDS),
])


def _create_security() -> CompositeCommandSecurity:
    return CompositeCommandSecurity([
        BlockedPatternSecurity(),
        WhitelistCommandSecurity(settings.ALLOWED_COMMANDS),
    ])


def _is_command_safe(command: str) -> tuple[bool, str]:
    security = _create_security()
    return security.is_safe(command)


def run_command(command: str, cwd: Optional[str] = None) -> str:
    """Ejecuta un comando en el sistema local.
    
    Args:
        command: Comando a executar
        cwd: Directorio de trabajo (opcional)
    
    Returns:
        Resultado del comando
    """
    if not command or not command.strip():
        return "Error: El comando no puede estar vacío."
    
    is_safe, reason = _is_command_safe(command)
    if not is_safe:
        return f"❌ **Seguridad:** {reason}"
    
    try:
        if cwd:
            if not os.path.exists(cwd):
                return f"Error: El directorio '{cwd}' no existe"
            work_dir = cwd
        else:
            work_dir = os.getcwd()
        
        result = subprocess.run(
            command,
            shell=True,
            cwd=work_dir,
            capture_output=True,
            text=True,
            timeout=60,
        )
        
        cmd_result = CommandResult(
            stdout=result.stdout,
            stderr=result.stderr,
            returncode=result.returncode,
            success=result.returncode == 0,
            message="OK" if result.returncode == 0 else f"Exit code: {result.returncode}"
        )
        
        return cmd_result.to_string()
        
    except subprocess.TimeoutExpired:
        return "❌ Timeout: El comando tardó más de 60 segundos"
    except PermissionError:
        return "❌ Permiso denegado: No tienes permisos para executar este comando"
    except FileNotFoundError:
        return f"❌ Comando no encontrado: {command.split()[0]}"
    except Exception as e:
        return f"❌ Error ao executar comando: {str(e)}"


def list_allowed_commands() -> str:
    """Lista los comandos permitidos en el sistema."""
    from config.settings import ALLOWED_COMMANDS
    
    result = ["⚡ **Comandos permitidos:**\n"]
    
    for cmd in sorted(ALLOWED_COMMANDS):
        result.append(f"  • `{cmd}`")
    
    result.append("\n📝 **Usage:** `run_command('npm install', cwd='/path/to/project')`")
    
    return "\n".join(result)


def get_working_directory() -> str:
    """Retorna el directorio de trabajo actual."""
    return f"📁 Directorio actual: `{os.getcwd()}`"


def read_file(file_path: str, max_lines: int = 100) -> str:
    """Lee un archivo del sistema.
    
    Args:
        file_path: Ruta al archivo
        max_lines: Máximo de líneas a leer
    
    Returns:
        Contenido del archivo
    """
    if not file_path:
        return "Error: Ruta de archivo requerida"
    
    request = FileReadRequest(file_path=file_path, max_lines=max_lines)
    
    if request.extension not in ALLOWED_EXTENSIONS and request.extension not in ['.md', '.txt', '.json', '.yaml', '.yml', '.toml']:
        return f"Error: Extensión de archivo '{request.extension}' no permitida"
    
    if not os.path.exists(file_path):
        return f"Error: Archivo '{file_path}' no existe"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = []
            for i, line in enumerate(f):
                if i >= max_lines:
                    lines.append(f"\n... (mostradas primeras {max_lines} líneas)")
                    break
                lines.append(line.rstrip())
            
            result = FileReadResult(
                content="\n".join(lines),
                lines_read=min(i + 1, max_lines),
                truncated=i >= max_lines,
            )
        
        prefix = f"📄 **Archivo: {file_path}**\n"
        if result.truncated:
            prefix += f"(mostradas {max_lines} líneas)\n"
        prefix += "\n"
        
        return prefix + result.content
        
    except Exception as e:
        return f"Error al leer archivo: {str(e)}"