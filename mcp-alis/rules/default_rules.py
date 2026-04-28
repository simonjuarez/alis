"""Reglas de código por defecto para el MCP de Alis.

Estas son reglas genéricas que puedes personalizar editando este archivo.
"""

CODING_RULES = {
    "naming": {
        "variables": "snake_case",
        "functions": "snake_case", 
        "classes": "PascalCase",
        "constants": "UPPER_SNAKE_CASE",
        "files": "snake_case",
    },
    "structure": {
        "max_line_length": 100,
        "max_function_lines": 50,
        "max_file_lines": 500,
        "indent_size": 4,
    },
    "docstrings": {
        "required": True,
        "style": "google",  # google, numpy, sphinx
    },
    "imports": {
        "sort": "alphabetical",
        "separate_groups": True,
    },
    "security": {
        "no_hardcoded_secrets": True,
        "no_eval": True,
        "no_exec": True,
    },
}

LANGUAGE_CONFIGS = {
    "python": {
        "extension": ".py",
        "comment": "#",
        "docstring_required": True,
    },
    "javascript": {
        "extension": ".js",
        "comment": "//",
        "docstring_required": False,
    },
    "typescript": {
        "extension": ".ts",
        "comment": "//",
        "docstring_required": True,
    },
    "go": {
        "extension": ".go",
        "comment": "//",
        "docstring_required": True,
    },
    "rust": {
        "extension": ".rs",
        "comment": "//",
        "docstring_required": True,
    },
}


def get_rule_description(rule_category: str, rule_name: str) -> str:
    """Retorna descripción de una regla específica."""
    descriptions = {
        "naming/variables": "Las variables deben usar snake_case (ej: mi_variable)",
        "naming/functions": "Las funciones deben usar snake_case (ej: mi_funcion)",
        "naming/classes": "Las clases deben usar PascalCase (ej: MiClase)",
        "structure/max_line_length": "Las líneas no deben exceder 100 caracteres",
        "structure/max_function_lines": "Las funciones no deben exceder 50 líneas",
        "docstrings/required": "Todas las funciones deben tener docstrings",
    }
    return descriptions.get(f"{rule_category}/{rule_name}", "Regla no documentada")


def list_all_rules() -> list[dict]:
    """Lista todas las reglas disponibles."""
    rules = []
    for category, rules_dict in CODING_RULES.items():
        if isinstance(rules_dict, dict):
            for rule_name, rule_value in rules_dict.items():
                rules.append({
                    "category": category,
                    "name": rule_name,
                    "value": rule_value,
                    "description": get_rule_description(category, rule_name),
                })
    return rules