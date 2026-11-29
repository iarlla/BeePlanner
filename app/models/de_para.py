"""De-Para de eixos da roda (RN2) em transação.

Reatribui as metas dos eixos de origem aos eixos de destino com UPDATE em
dim_metas.eixo_id; nenhuma meta é apagada. Commit no fim, rollback em erro.
"""
from __future__ import annotations

_SQL_EXISTE_EIXO = "SELECT id_eixo FROM dim_eixos WHERE id_eixo = %s"

_SQL_MOVER = "UPDATE dim_metas SET eixo_id = %s WHERE eixo_id = %s"


def aplicar_de_para(conn, mapa: dict[int, int]) -> int:
    """Move metas de cada eixo origem para o destino numa transação; devolve metas movidas."""
    if not mapa:
        raise ValueError("mapa De-Para vazio")
    try:
        with conn.cursor() as cur:
            for destino in sorted(set(mapa.values())):
                cur.execute(_SQL_EXISTE_EIXO, (destino,))
                if not cur.fetchone():
                    raise ValueError(f"eixo de destino inexistente: {destino}")
            movidas = 0
            for origem, destino in mapa.items():
                cur.execute(_SQL_MOVER, (destino, origem))
                if cur.rowcount and cur.rowcount > 0:
                    movidas += cur.rowcount
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return movidas
