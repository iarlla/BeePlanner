"""Controller do dashboard: progresso anual por eixo para a roda da vida."""

from __future__ import annotations

from typing import Callable

from app.models.execucao import contar_por_meta
from app.models.meta import listar_metas

MIN_EIXOS = 3
MAX_EIXOS = 12


def _percentual(checkins: int, alvo: int) -> float:
    """check-ins / alvo_75_percent limitado a 1.0; 0 se o alvo for 0."""
    if alvo <= 0:
        return 0.0
    return min(1.0, checkins / alvo)


class DashboardController:
    """Lê metas e check-ins do ano e agrega o progresso por eixo; fecha a conexão."""

    def __init__(self, fabrica_conexao: Callable):
        self._fabrica = fabrica_conexao

    def resumo(self, ano: int) -> dict:
        """Devolve {ano, eixos[], total_checkins, total_alvo, percentual, roda_valida}.

        Cada eixo traz eixo_id, checkins, alvo e percentual (0.0 a 1.0). No máximo 12
        eixos (ordem de eixo_id); roda_valida indica se há de 3 a 12 eixos para desenhar.
        """
        conn = self._fabrica()
        try:
            metas = listar_metas(conn)
            contagem = contar_por_meta(conn, ano)
        finally:
            conn.close()

        por_eixo: dict[int, dict] = {}
        total_checkins = 0
        total_alvo = 0
        for meta in metas:
            checkins = contagem.get(meta.id, 0)
            alvo = meta.alvo_75_percent or 0
            total_checkins += checkins
            total_alvo += alvo
            if meta.eixo_id is None:
                continue
            eixo = por_eixo.setdefault(
                meta.eixo_id, {"eixo_id": meta.eixo_id, "checkins": 0, "alvo": 0}
            )
            eixo["checkins"] += checkins
            eixo["alvo"] += alvo

        eixos = [por_eixo[i] for i in sorted(por_eixo)][:MAX_EIXOS]
        for eixo in eixos:
            eixo["percentual"] = _percentual(eixo["checkins"], eixo["alvo"])
        return {
            "ano": ano,
            "eixos": eixos,
            "total_checkins": total_checkins,
            "total_alvo": total_alvo,
            "percentual": _percentual(total_checkins, total_alvo),
            "roda_valida": MIN_EIXOS <= len(eixos) <= MAX_EIXOS,
        }
