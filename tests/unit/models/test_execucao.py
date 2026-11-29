import dataclasses
from datetime import date
from pathlib import Path

import pytest

from app.models import execucao
from app.models.execucao import Execucao, contar_por_meta, listar_execucoes


class _CursorFalso:
    def __init__(self, linhas=None):
        self.executados = []
        self._linhas = list(linhas or [])

    def execute(self, sql, params=None):
        self.executados.append((" ".join(sql.split()), params))

    def fetchall(self):
        return list(self._linhas)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _ConexaoFalsa:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


def _test_listar_execucoes_filtra_intervalo_inclusivo_e_ordena():
    cur = _CursorFalso()
    listar_execucoes(_ConexaoFalsa(cur), date(2026, 1, 1), date(2026, 1, 31))
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert "FROM fact_execucoes" in sql
    assert "data_conclusao BETWEEN %s AND %s" in sql
    assert sql.endswith("ORDER BY data_conclusao, meta_id")
    assert params == (date(2026, 1, 1), date(2026, 1, 31))


def _test_listar_execucoes_devolve_dataclasses():
    linhas = [(1, 3, date(2026, 1, 2), "Google Tasks"), (2, 4, date(2026, 1, 2), "manual")]
    itens = listar_execucoes(_ConexaoFalsa(_CursorFalso(linhas)), date(2026, 1, 1), date(2026, 1, 31))
    assert itens == [
        Execucao(1, 3, date(2026, 1, 2), "Google Tasks"),
        Execucao(2, 4, date(2026, 1, 2), "manual"),
    ]
    with pytest.raises(dataclasses.FrozenInstanceError):
        itens[0].meta_id = 9


def _test_contar_por_meta_filtra_ano_e_agrupa():
    cur = _CursorFalso([(3, 10), (4, 2)])
    assert contar_por_meta(_ConexaoFalsa(cur), 2026) == {3: 10, 4: 2}
    sql, params = cur.executados[0]
    assert "FROM fact_execucoes" in sql
    assert "data_conclusao BETWEEN %s AND %s" in sql
    assert "GROUP BY meta_id" in sql
    assert params == (date(2026, 1, 1), date(2026, 12, 31))


def _test_contar_por_meta_vazio():
    assert contar_por_meta(_ConexaoFalsa(_CursorFalso()), 2027) == {}


def _test_execucao_sem_fstring_em_sql():
    fonte = Path(execucao.__file__).read_text(encoding="utf-8")
    assert 'f"""' not in fonte and "f'''" not in fonte and ".format(" not in fonte
