import dataclasses

import pytest

from app.models.frequencia import Frequencia, listar_frequencias


class _CursorFalso:
    def __init__(self, linhas=None):
        self.executados = []
        self._linhas = list(linhas or [])
        self.fechado = False

    def execute(self, sql, params=None):
        self.executados.append((" ".join(sql.split()), params))

    def fetchall(self):
        return list(self._linhas)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.fechado = True
        return False


class _ConexaoFalsa:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


def _test_listar_frequencias_faz_select_ordenado_por_id_e_fecha_cursor():
    cur = _CursorFalso()
    listar_frequencias(_ConexaoFalsa(cur))
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert sql.startswith("SELECT")
    assert "FROM dim_frequencias" in sql
    assert sql.endswith("ORDER BY id")
    assert params is None
    assert cur.fechado is True


def _test_listar_frequencias_devolve_dataclass_imutavel():
    linhas = [
        (1, "Diária", "DIARIO"),
        (2, "Semanal", "SEMANAL"),
        (3, "Mensal", "MENSAL"),
    ]
    itens = listar_frequencias(_ConexaoFalsa(_CursorFalso(linhas)))
    assert itens == [
        Frequencia(1, "Diária", "DIARIO"),
        Frequencia(2, "Semanal", "SEMANAL"),
        Frequencia(3, "Mensal", "MENSAL"),
    ]
    assert all(type(i) is Frequencia for i in itens)
    with pytest.raises(dataclasses.FrozenInstanceError):
        itens[0].tipo = "x"


def _test_listar_frequencias_vazio():
    assert listar_frequencias(_ConexaoFalsa(_CursorFalso())) == []
