"""Fixtures de contrato: carrega e valida JSON Schemas de specs/schemas."""
import json
from pathlib import Path

import jsonschema
import pytest

_DIR_SCHEMAS = Path(__file__).resolve().parents[2] / "specs" / "schemas"
_NOMES = ("google_tasks", "notion_import", "meta_entity")


def _carregar(nome: str) -> dict:
    with open(_DIR_SCHEMAS / f"{nome}.schema.json", encoding="utf-8") as arq:
        return json.load(arq)


@pytest.fixture(scope="session")
def schemas_validos() -> dict:
    """Carrega os três schemas, garantindo que cada um é um Draft 2020-12 válido."""
    schemas = {}
    for nome in _NOMES:
        schema = _carregar(nome)
        jsonschema.Draft202012Validator.check_schema(schema)
        schemas[nome] = schema
    return schemas


@pytest.fixture(scope="session")
def validador(schemas_validos):
    """Devolve função validador(nome) -> Draft202012Validator do schema pedido."""
    def _obter(nome: str) -> jsonschema.Draft202012Validator:
        return jsonschema.Draft202012Validator(
            schemas_validos[nome],
            format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
        )
    return _obter
