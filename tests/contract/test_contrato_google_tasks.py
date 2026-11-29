"""Contrato: payloads da API Google Tasks contra o schema e o mapeamento."""
from datetime import date, datetime, timezone

import jsonschema
import pytest

from app.services.google_tasks_service import mapear_tarefa

PENDENTE = {
    "kind": "tasks#task",
    "id": "t-pend",
    "title": "  Ler capítulo  ",
    "status": "needsAction",
    "due": "2026-03-10T00:00:00.000Z",
    "updated": "2026-03-01T12:00:00.000Z",
}
CONCLUIDA = {
    "kind": "tasks#task",
    "id": "t-conc",
    "title": "Treinar",
    "status": "completed",
    "due": "2026-03-05T00:00:00.000Z",
    "completed": "2026-03-06T14:30:00.000Z",
    "updated": "2026-03-06T14:30:00.000Z",
}
SEM_PRAZO = {
    "kind": "tasks#task",
    "id": "t-sem",
    "title": "Organizar mesa",
    "status": "needsAction",
    "updated": "2026-03-02T09:00:00.000Z",
}


def test_check_schema_dos_tres_schemas(schemas_validos):
    assert set(schemas_validos) == {"google_tasks", "notion_import", "meta_entity"}


@pytest.mark.parametrize("tarefa", [PENDENTE, CONCLUIDA, SEM_PRAZO])
def test_exemplos_validam_no_schema(validador, tarefa):
    validador("google_tasks").validate(tarefa)


@pytest.mark.parametrize("tarefa, esperado", [
    (PENDENTE, {"id_externo": "t-pend", "titulo": "Ler capítulo",
                "data": date(2026, 3, 10), "status": "pendente", "concluida_em": None}),
    (CONCLUIDA, {"id_externo": "t-conc", "titulo": "Treinar",
                 "data": date(2026, 3, 5), "status": "concluida",
                 "concluida_em": datetime(2026, 3, 6, 14, 30, tzinfo=timezone.utc)}),
    (SEM_PRAZO, {"id_externo": "t-sem", "titulo": "Organizar mesa",
                 "data": date(2026, 3, 2), "status": "pendente", "concluida_em": None}),
])
def test_mapear_tarefa_respeita_contrato(validador, tarefa, esperado):
    validador("google_tasks").validate(tarefa)
    linha = mapear_tarefa(tarefa, "lista-1")
    assert linha["origem"] == "google_tasks"
    assert linha["tipo"] == "tarefa"
    for chave, valor in esperado.items():
        assert linha[chave] == valor


def test_tarefa_sem_id_rejeitada(validador):
    sem_id = {k: v for k, v in PENDENTE.items() if k != "id"}
    with pytest.raises(jsonschema.ValidationError):
        validador("google_tasks").validate(sem_id)
