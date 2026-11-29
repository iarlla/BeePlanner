"""Controller do calendário: dias do mês com itens da agenda e check-ins."""

from __future__ import annotations

import calendar
from datetime import date
from typing import Callable

from app.models.calendario import listar_dias
from app.models.consulta import buscar_itens
from app.models.execucao import listar_execucoes


class CalendarioController:
    """Monta o mês a partir dos models; recebe uma fábrica de conexão e fecha cada conexão."""

    def __init__(self, fabrica_conexao: Callable):
        self._fabrica = fabrica_conexao

    def mes(self, ano: int, mes: int) -> list[dict]:
        """Devolve, em ordem, {"dia", "itens", "checkins"} para cada dia do mês."""
        inicio = date(ano, mes, 1)
        fim = date(ano, mes, calendar.monthrange(ano, mes)[1])
        conn = self._fabrica()
        try:
            dias = listar_dias(conn, inicio, fim)
            itens = buscar_itens(conn, inicio, fim)
            execucoes = listar_execucoes(conn, inicio, fim)
        finally:
            conn.close()
        return [
            {
                "dia": dia,
                "itens": [i for i in itens if i.data == dia.data],
                "checkins": [e for e in execucoes if e.data_conclusao == dia.data],
            }
            for dia in dias
        ]
