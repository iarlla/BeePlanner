"""Leitura de fact_execucoes (check-ins de metas, um por meta por dia), só leitura."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

_SQL_LISTAR = """
SELECT id, meta_id, data_conclusao, fonte_origem
FROM fact_execucoes
WHERE data_conclusao BETWEEN %s AND %s
ORDER BY data_conclusao, meta_id
"""

_SQL_CONTAR = """
SELECT meta_id, COUNT(*)
FROM fact_execucoes
WHERE data_conclusao BETWEEN %s AND %s
GROUP BY meta_id
"""


@dataclass(frozen=True)
class Execucao:
    """Um check-in de meta numa data, com a fonte de origem."""

    id: int
    meta_id: int
    data_conclusao: date
    fonte_origem: str


def listar_execucoes(conn, inicio: date, fim: date) -> list[Execucao]:
    """Lê os check-ins entre inicio e fim (inclusive), ordenados por data e meta."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LISTAR, (inicio, fim))
        linhas = cur.fetchall()
    return [Execucao(*tuple(linha)) for linha in linhas]


def contar_por_meta(conn, ano: int) -> dict[int, int]:
    """Conta os check-ins do ano por meta_id."""
    with conn.cursor() as cur:
        cur.execute(_SQL_CONTAR, (date(ano, 1, 1), date(ano, 12, 31)))
        linhas = cur.fetchall()
    return {int(meta_id): int(n) for meta_id, n in linhas}
