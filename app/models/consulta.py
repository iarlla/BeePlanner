"""Leitura dos itens do período e da ata do dia no PostgreSQL, devolvendo dados simples para o modelo."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

_SQL_ITENS = """
SELECT tipo, titulo, data, inicio, fim, status, origem
FROM fact_itens_agenda
WHERE data BETWEEN %s AND %s
ORDER BY data, inicio, titulo
"""

_SQL_ATA = """
SELECT texto_completo FROM diario_bordo
WHERE data_diario = %s
"""


@dataclass(frozen=True)
class Item:
    """Item simples de tarefa/evento consumido pelo modelo HTML, sem dependência de banco."""

    tipo: str
    titulo: str
    data: date
    inicio: datetime | None
    fim: datetime | None
    status: str
    origem: str


def buscar_itens(conn, inicio: date, fim: date) -> list[Item]:
    """Lê fact_itens_agenda com data entre inicio e fim (inclusivo), ordenado por data, início e título."""
    with conn.cursor() as cur:
        cur.execute(_SQL_ITENS, (inicio, fim))
        linhas = cur.fetchall()
    return [Item(*tuple(linha)) for linha in linhas]


def buscar_ata(conn, dia: date) -> str | None:
    """Lê o texto da ata do dia em diario_bordo, só leitura."""
    with conn.cursor() as cur:
        cur.execute(_SQL_ATA, (dia,))
        linha = cur.fetchone()
    return None if linha is None else linha[0]
