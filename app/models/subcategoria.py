"""Leitura das subcategorias (áreas da vida) em dim_subcategorias, só leitura."""

from __future__ import annotations

from dataclasses import dataclass

_SQL_LISTAR = """
SELECT id, nome, area_vida
FROM dim_subcategorias
ORDER BY id
"""


@dataclass(frozen=True)
class Subcategoria:
    """Uma linha de dim_subcategorias."""

    id: int
    nome: str
    area_vida: str


def listar_subcategorias(conn) -> list[Subcategoria]:
    """Lê todas as subcategorias ordenadas por id."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LISTAR)
        linhas = cur.fetchall()
    return [Subcategoria(*tuple(linha)) for linha in linhas]
