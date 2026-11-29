import dataclasses
from datetime import date
from pathlib import Path

import pytest

from app.models import calendario
from app.models.calendario import DiaCalendario, listar_dias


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


def _test_listar_dias_filtra_intervalo_inclusivo_com_parametros():
    cur = _CursorFalso()
    listar_dias(_ConexaoFalsa(cur), date(2026, 11, 1), date(2026, 11, 30))
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert "FROM dim_calendario" in sql
    assert "data_id BETWEEN %s AND %s" in sql
    assert sql.endswith("ORDER BY data_id")
    assert params == (date(2026, 11, 1), date(2026, 11, 30))


def _test_listar_dias_devolve_dataclasses_com_dia_semana_iso():
    linhas = [
        (date(2026, 11, 29), 2026, 11, 29, 7, True, False),
        (date(2026, 11, 30), 2026, 11, 30, 1, False, False),
    ]
    dias = listar_dias(_ConexaoFalsa(_CursorFalso(linhas)), date(2026, 11, 29), date(2026, 11, 30))
    assert dias == [
        DiaCalendario(date(2026, 11, 29), 2026, 11, 29, 7, True, False),
        DiaCalendario(date(2026, 11, 30), 2026, 11, 30, 1, False, False),
    ]
    assert [d.dia_semana for d in dias] == [d.data.isoweekday() for d in dias]
    with pytest.raises(dataclasses.FrozenInstanceError):
        dias[0].ano = 2027


def _test_listar_dias_sem_fstring_em_sql():
    fonte = Path(calendario.__file__).read_text(encoding="utf-8")
    assert 'f"""' not in fonte and "f'''" not in fonte and ".format(" not in fonte
