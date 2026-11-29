"""Leitura do catálogo de frequências das metas em dim_frequencias, só leitura."""

from __future__ import annotations

from dataclasses import dataclass

_SQL_LISTAR = """
SELECT id, nome, tipo
FROM dim_frequencias
ORDER BY id
"""


@dataclass(frozen=True)
class Frequencia:
    """Uma linha de dim_frequencias (tipo: DIARIO, SEMANAL, MENSAL...)."""

    id: int
    nome: str
    tipo: str


def listar_frequencias(conn) -> list[Frequencia]:
    """Lê o catálogo de frequências ordenado por id."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LISTAR)
        linhas = cur.fetchall()
    return [Frequencia(*tuple(linha)) for linha in linhas]
