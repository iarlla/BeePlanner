"""Leitura de dim_calendario (um registro por dia, dia da semana ISO 1..7), só leitura."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

_SQL_LISTAR = """
SELECT data_id, ano, mes, dia, dia_semana, is_fim_semana, is_bissexto
FROM dim_calendario
WHERE data_id BETWEEN %s AND %s
ORDER BY data_id
"""


@dataclass(frozen=True)
class DiaCalendario:
    """Um dia de dim_calendario; dia_semana é ISO (segunda = 1 ... domingo = 7)."""

    data: date
    ano: int
    mes: int
    dia: int
    dia_semana: int
    fim_de_semana: bool
    bissexto: bool


def listar_dias(conn, inicio: date, fim: date) -> list[DiaCalendario]:
    """Lê os dias entre inicio e fim (inclusive) em ordem de data."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LISTAR, (inicio, fim))
        linhas = cur.fetchall()
    return [
        DiaCalendario(d, int(a), int(m), int(di), int(ds), bool(fs), bool(bi))
        for d, a, m, di, ds, fs, bi in linhas
    ]
