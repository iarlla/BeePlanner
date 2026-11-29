import dataclasses
from datetime import date, datetime, timezone

import pytest

from app.models.consulta import Item, buscar_ata, buscar_itens


class _CursorFalso:
    def __init__(self, linhas=None, um=None):
        self.executados = []
        self._linhas = list(linhas or [])
        self._um = um

    def execute(self, sql, params=None):
        self.executados.append((" ".join(sql.split()), params))

    def fetchall(self):
        return list(self._linhas)

    def fetchone(self):
        return self._um

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _ConexaoFalsa:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


def _test_buscar_itens_filtra_periodo_inclusivo_e_ordena():
    cur = _CursorFalso()
    buscar_itens(_ConexaoFalsa(cur), date(2026, 11, 23), date(2026, 11, 29))
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert sql.startswith("SELECT")
    assert "FROM fact_itens_agenda" in sql
    assert "data BETWEEN %s AND %s" in sql
    assert sql.endswith("ORDER BY data, inicio, titulo")
    assert params == (date(2026, 11, 23), date(2026, 11, 29))


def _test_buscar_itens_devolve_itens_congelados():
    inicio = datetime(2026, 11, 23, 13, tzinfo=timezone.utc)
    fim = datetime(2026, 11, 23, 14, tzinfo=timezone.utc)
    linhas = [
        ("evento", "Reunião", date(2026, 11, 23), inicio, fim, "pendente", "google_calendar"),
        ("tarefa", "Ler", date(2026, 11, 24), None, None, "concluida", "google_tasks"),
    ]
    itens = buscar_itens(_ConexaoFalsa(_CursorFalso(linhas)), date(2026, 11, 23), date(2026, 11, 29))
    assert itens == [
        Item("evento", "Reunião", date(2026, 11, 23), inicio, fim, "pendente", "google_calendar"),
        Item("tarefa", "Ler", date(2026, 11, 24), None, None, "concluida", "google_tasks"),
    ]
    assert all(type(i) is Item for i in itens)
    with pytest.raises(dataclasses.FrozenInstanceError):
        itens[0].titulo = "x"


def _test_buscar_itens_vazio():
    assert buscar_itens(_ConexaoFalsa(_CursorFalso()), date(2026, 1, 1), date(2026, 1, 1)) == []


def _test_buscar_ata_sem_ata_devolve_none():
    cur = _CursorFalso(um=None)
    assert buscar_ata(_ConexaoFalsa(cur), date(2026, 11, 29)) is None
    sql, params = cur.executados[0]
    assert sql.startswith("SELECT texto_completo FROM diario_bordo")
    assert "data_diario = %s" in sql
    assert params == (date(2026, 11, 29),)


def _test_buscar_ata_devolve_texto_e_so_le():
    cur = _CursorFalso(um=("<p>ata</p>",))
    assert buscar_ata(_ConexaoFalsa(cur), date(2026, 11, 29)) == "<p>ata</p>"
    assert len(cur.executados) == 1
    assert all(s.startswith("SELECT") for s, _ in cur.executados)
