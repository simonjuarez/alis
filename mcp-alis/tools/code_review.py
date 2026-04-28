"""Herramienta de revisión automática de código.

Revisa código contra las reglas definidas usando Facade Pattern y Value Objects.
"""

import re
import logging
from typing import Optional
from enum import Enum
from dataclasses import dataclass, field

from rules.default_rules import CODING_RULES, LANGUAGE_CONFIGS

logger = logging.getLogger(__name__)


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class CodeRule:
    """Value Object para regla de código."""
    name: str
    category: str
    severity: Severity
    message: str
    line: Optional[int] = None


@dataclass
class ReviewResult:
    """Resultado de revisión de código."""
    issues: list = field(default_factory=list)

    def add_issue(self, severity: Severity, rule: str, message: str, line: Optional[int] = None):
        self.issues.append(CodeRule(
            name=rule,
            category=rule.split("/")[0] if "/" in rule else "general",
            severity=severity,
            message=message,
            line=line,
        ))

    @property
    def errors(self) -> list:
        return [i for i in self.issues if i.severity == Severity.ERROR]

    @property
    def warnings(self) -> list:
        return [i for i in self.issues if i.severity == Severity.WARNING]

    @property
    def infos(self) -> list:
        return [i for i in self.issues if i.severity == Severity.INFO]

    def to_string(self, language: str, code: str) -> str:
        if not self.issues:
            return f"✅ **Revisión completada para {language}**\n\nNo se encontraron problemas importantes.\n\nCódigo revisado: {len(code.split(chr(10)))} líneas"

        report = [f"📋 **Revisión de código ({language})**\n"]
        report.append(f"Total de problemas encontrados: {len(self.issues)}\n")

        if self.errors:
            report.append("\n🚨 **Errores:**")
            for issue in self.errors:
                report.append(f"  - [{issue.name}] {issue.message}")

        if self.warnings:
            report.append("\n⚠️ **Advertencias:**")
            for issue in self.warnings:
                line_info = f" (línea {issue.line})" if issue.line else ""
                report.append(f"  - [{issue.name}]{line_info} {issue.message}")

        if self.infos:
            report.append("\n💡 **Sugerencias:**")
            for issue in self.infos:
                report.append(f"  - [{issue.name}] {issue.message}")

        return "\n".join(report)


class CodeLinter:
    """Interface base para linters."""

    def lint(self, code: str) -> ReviewResult:
        raise NotImplementedError


class PythonLinter(CodeLinter):
    """Linter para Python."""

    def lint(self, code: str) -> ReviewResult:
        result = ReviewResult()
        lines = code.split('\n')
        rules = CODING_RULES

        self._check_docstrings(code, result)
        self._check_line_length(lines, result, rules)
        self._check_hardcoded_secrets(code, result)
        self._check_dangerous_functions(code, result)
        self._check_naming_conventions(code, result)
        self._check_imports(lines, result)
        self._check_function_length(lines, result, rules)

        return result

    def _check_docstrings(self, code: str, result: ReviewResult):
        if "def " in code or "class " in code:
            if not re.search(r'""".*?"""', code, re.DOTALL) and not re.search(r"'''.*?'''", code, re.DOTALL):
                result.add_issue(
                    Severity.WARNING,
                    "docstrings",
                    "Las funciones/clases deberían tener docstrings"
                )

    def _check_line_length(self, lines: list, result: ReviewResult, rules: dict):
        max_line_length = rules.get("structure", {}).get("max_line_length", 100)
        for i, line in enumerate(lines, 1):
            if len(line) > max_line_length:
                result.add_issue(
                    Severity.WARNING,
                    "max_line_length",
                    f"Línea {i} excede {max_line_length} caracteres ({len(line)})",
                    line=i
                )

    def _check_hardcoded_secrets(self, code: str, result: ReviewResult):
        secret_patterns = [
            (r'password\s*=\s*["\'][^"\']+["\']', "Posible contraseña hardcodeada"),
            (r'api_key\s*=\s*["\'][^"\']+["\']', "Posible API key hardcodeada"),
            (r'secret\s*=\s*["\'][^"\']+["\']', "Posible secreto hardcodeado"),
            (r'token\s*=\s*["\'][^"\']{20,}["\']', "Posible token hardcodeado"),
            (r'Bearer\s+[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+', "Posible token Bearer hardcodeado"),
        ]
        for pattern, message in secret_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                result.add_issue(Severity.ERROR, "no_hardcoded_secrets", message)

    def _check_dangerous_functions(self, code: str, result: ReviewResult):
        if "eval(" in code or "exec(" in code:
            result.add_issue(
                Severity.ERROR,
                "no_eval",
                "Uso de eval() o exec() no recomendado por seguridad"
            )

    def _check_naming_conventions(self, code: str, result: ReviewResult):
        for match in re.finditer(r'([A-Z][A-Za-z0-9_]+)\s*=', code):
            var_name = match.group(1)
            if var_name not in ["True", "False", "None"] and not var_name.startswith("_"):
                result.add_issue(
                    Severity.INFO,
                    "naming/variables",
                    f"Variable '{var_name}' debería usar snake_case"
                )

        for match in re.finditer(r'def\s+([A-Z][A-Za-z0-9_]+)', code):
            result.add_issue(
                Severity.INFO,
                "naming/functions",
                f"Función '{match.group(1)}' debería usar snake_case"
            )

        for match in re.finditer(r'class\s+([a-z][a-z0-9_]+)', code):
            result.add_issue(
                Severity.INFO,
                "naming/classes",
                f"Clase '{match.group(1)}' debería usar PascalCase"
            )

    def _check_imports(self, lines: list, result: ReviewResult):
        import_lines = [line for line in lines if line.strip().startswith(('import ', 'from '))]
        sorted_imports = sorted(import_lines, key=lambda x: x.strip())
        if import_lines != sorted_imports:
            result.add_issue(
                Severity.INFO,
                "imports",
                "Los imports deberían estar ordenados alfaabéticamente"
            )

    def _check_function_length(self, lines: list, result: ReviewResult, rules: dict):
        max_func_lines = rules.get("structure", {}).get("max_function_lines", 50)
        in_function = False
        func_start = 0
        func_lines = 0

        for i, line in enumerate(lines):
            if re.match(r'def\s+\w+', line):
                in_function = True
                func_start = i
                func_lines = 0
            elif in_function:
                if line.strip() and not line.startswith((' ', '\t')):
                    if func_lines > max_func_lines:
                        result.add_issue(
                            Severity.WARNING,
                            "max_function_lines",
                            f"Función excede {max_func_lines} líneas ({func_lines})",
                            line=func_start + 1
                        )
                    in_function = False
                else:
                    func_lines += 1


class CodeReviewFacade:
    """Facade para revisión de código."""

    _linters = {
        "python": PythonLinter(),
    }

    def review(self, code: str, language: str = "python") -> str:
        if language not in LANGUAGE_CONFIGS:
            return f"Lenguaje no soportado: {language}. Soportados: {', '.join(LANGUAGE_CONFIGS.keys())}"

        if not code or not code.strip():
            return "Error: El código no puede estar vacío."

        linter = self._linters.get(language)
        if not linter:
            return f"Lenguaje no soportado: {language}"

        result = linter.lint(code)
        return result.to_string(language, code)


_code_review_facade = CodeReviewFacade()


def review_code(code: str, language: str = "python") -> str:
    """Revisa código usando reglas de estilo.
    
    Args:
        code: Código a revisar
        language: python, javascript, typescript, go, rust
    
    Returns:
        Reporte de revisión con problemas encontrados
    """
    return _code_review_facade.review(code, language)


def check_rule(rule_name: str) -> str:
    """Retorna información sobre una regla específica."""
    from rules.default_rules import get_rule_description
    
    parts = rule_name.split("/")
    if len(parts) == 2:
        category, name = parts
        description = get_rule_description(category, name)
        return f"**Regla: {rule_name}**\n\n{description}"
    return f"Formato de regla inválido. Usa 'categoría/nombre' (ej: naming/functions)"