"""Testes do CalendarioController com models substituídos por monkeypatch."""

from datetime import date

from app.controllers import calendario_controller as cc
from app.models.calendario import DiaCalendario
from app.models.consulta import Item
from app.models.execucao import Execucao


class _ConexaoFalsa:
    def __init__(self):
        self.fechada = False

    def close(self):
        self.fechada = True


def test_mes_agrupa_itens_e_checkins_por_dia(monkeypatch):
    periodos = []

    def dias(conn, inicio, fim):
        periodos.append((inicio, fim))
        return [
            DiaCalendario(date(2026, 2, 1), 2026, 2, 1, 7, True, False),
            DiaCalendario(date(2026, 2, 2), 2026, 2, 2, 1, False, False),
        ]

    item = Item("tarefa", "Pagar", date(2026, 2, 2), None, None, "aberta", "google")
    exe = Execucao(1, 5, date(2026, 2, 1), "app")
    monkeypatch.setattr(cc, "listar_dias", dias)
    monkeypatch.setattr(cc, "buscar_itens", lambda conn, i, f: [item])
    monkeypatch.setattr(cc, "listar_execucoes", lambda conn, i, f: [exe])
    conn = _ConexaoFalsa()

    resultado = cc.CalendarioController(lambda: conn).mes(2026, 2)

    assert periodos == [(date(2026, 2, 1), date(2026, 2, 28))]
    assert [d["dia"].data for d in resultado] == [date(2026, 2, 1), date(2026, 2, 2)]
    assert resultado[0]["itens"] == [] and resultado[0]["checkins"] == [exe]
    assert resultado[1]["itens"] == [item] and resultado[1]["checkins"] == []
    assert conn.fechada


def test_mes_fecha_conexao_em_erro(monkeypatch):
    def falha(conn, i, f):
        raise RuntimeError("x")

    monkeypatch.setattr(cc, "listar_dias", falha)
    conn = _ConexaoFalsa()
    try:
        cc.CalendarioController(lambda: conn).mes(2026, 12)
    except RuntimeError:
        pass
    assert conn.fechada
