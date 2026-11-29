"""Model da meta e leitura/gravação de dim_metas.

A gravação não faz commit: quem chama controla a transação.
"""

from __future__ import annotations

from dataclasses import dataclass

_SQL_LISTAR = """
SELECT id, subcategoria_id, eixo_id, frequencia_id, titulo, total_dias_100, alvo_75_percent
FROM dim_metas
ORDER BY subcategoria_id, titulo
"""

_SQL_INSERIR = """
INSERT INTO dim_metas
    (subcategoria_id, eixo_id, frequencia_id, titulo, total_dias_100, alvo_75_percent)
VALUES (%s, %s, %s, %s, %s, %s)
RETURNING id
"""

_SQL_ATUALIZAR = """
UPDATE dim_metas SET
    subcategoria_id = %s,
    eixo_id = %s,
    frequencia_id = %s,
    titulo = %s,
    total_dias_100 = %s,
    alvo_75_percent = %s
WHERE id = %s
RETURNING id
"""


@dataclass(frozen=True)
class Meta:
    """Uma meta de dim_metas, conforme meta_entity.schema.json."""

    id: int | None
    subcategoria_id: int
    eixo_id: int | None
    frequencia_id: int
    titulo: str
    total_dias_100: int
    alvo_75_percent: int

    def para_dict(self) -> dict:
        """Serializa a meta com as chaves exatas do schema."""
        return {
            "id": self.id,
            "subcategoria_id": self.subcategoria_id,
            "eixo_id": self.eixo_id,
            "frequencia_id": self.frequencia_id,
            "titulo": self.titulo,
            "total_dias_100": self.total_dias_100,
            "alvo_75_percent": self.alvo_75_percent,
        }


def listar_metas(conn) -> list[Meta]:
    """Lê todas as metas ordenadas por subcategoria e título."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LISTAR)
        linhas = cur.fetchall()
    return [Meta(*tuple(linha)) for linha in linhas]


def salvar_meta(conn, meta: Meta) -> int:
    """Insere (id None) ou atualiza a meta e devolve o id; não faz commit."""
    campos = (
        meta.subcategoria_id,
        meta.eixo_id,
        meta.frequencia_id,
        meta.titulo,
        meta.total_dias_100,
        meta.alvo_75_percent,
    )
    with conn.cursor() as cur:
        if meta.id is None:
            cur.execute(_SQL_INSERIR, campos)
        else:
            cur.execute(_SQL_ATUALIZAR, campos + (meta.id,))
        linha = cur.fetchone()
    return int(linha[0])
