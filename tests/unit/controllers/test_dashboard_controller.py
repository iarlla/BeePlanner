"""Testes do DashboardController com models substituídos por monkeypatch."""

from app.controllers import dashboard_controller as dc
from app.models.meta import Meta


class _ConexaoFalsa:
    def __init__(self):
        self.fechada = False

    def close(self):
        self.fechada = True


def _controller(monkeypatch, metas, contagem):
    conn = _ConexaoFalsa()
    anos = []
    monkeypatch.setattr(dc, "listar_metas", lambda c: metas)

    def contar(c, ano):
        anos.append(ano)
        return contagem

    monkeypatch.setattr(dc, "contar_por_meta", contar)
    return dc.DashboardController(lambda: conn), conn, anos


def _metas_por_eixo(n):
    return [Meta(i, 1, i, 1, f"m{i}", 100, 75) for i in range(1, n + 1)]


def test_resumo_agrupa_por_eixo_e_calcula_percentual(monkeypatch):
    metas = [
        Meta(1, 1, 10, 1, "a", 100, 75),
        Meta(2, 1, 10, 1, "b", 40, 30),
        Meta(3, 1, 20, 1, "c", 100, 75),
        Meta(4, 1, 30, 1, "d", 0, 0),
        Meta(5, 1, None, 1, "sem eixo", 10, 8),
    ]
    ctrl, conn, anos = _controller(monkeypatch, metas, {1: 50, 2: 10, 3: 200, 4: 5, 5: 3})
    r = ctrl.resumo(2026)
    assert anos == [2026] and conn.fechada
    eixos = {e["eixo_id"]: e for e in r["eixos"]}
    assert list(eixos) == [10, 20, 30]
    assert eixos[10]["checkins"] == 60 and eixos[10]["alvo"] == 105
    assert eixos[10]["percentual"] == 60 / 105
    assert eixos[20]["percentual"] == 1.0
    assert eixos[30]["percentual"] == 0.0
    assert r["ano"] == 2026
    assert r["total_checkins"] == 268
    assert r["total_alvo"] == 188
    assert r["roda_valida"] is True


def test_resumo_meta_com_alvo_none_conta_como_zero(monkeypatch):
    metas = [
        Meta(1, 1, 10, 1, "com eixo", 100, None),
        Meta(2, 1, 10, 1, "outra", 100, 75),
        Meta(3, 1, None, 1, "sem eixo", 100, None),
    ]
    ctrl, _, _ = _controller(monkeypatch, metas, {1: 20, 2: 30, 3: 7})
    r = ctrl.resumo(2026)
    eixos = {e["eixo_id"]: e for e in r["eixos"]}
    assert eixos[10]["checkins"] == 50 and eixos[10]["alvo"] == 75
    assert eixos[10]["percentual"] == 50 / 75
    assert r["total_checkins"] == 57
    assert r["total_alvo"] == 75
    assert r["percentual"] == 57 / 75


def test_resumo_menos_de_3_eixos_marca_roda_invalida(monkeypatch):
    ctrl, _, _ = _controller(monkeypatch, _metas_por_eixo(2), {})
    r = ctrl.resumo(2026)
    assert len(r["eixos"]) == 2
    assert r["roda_valida"] is False
    assert all(e["percentual"] == 0.0 for e in r["eixos"])


def test_resumo_limita_a_12_eixos(monkeypatch):
    ctrl, _, _ = _controller(monkeypatch, _metas_por_eixo(14), {})
    r = ctrl.resumo(2026)
    assert len(r["eixos"]) == 12
    assert r["roda_valida"] is True


def test_modulos_nao_importam_flet():
    import ast
    import inspect

    from app.controllers import sync_controller

    for modulo in (dc, sync_controller):
        arvore = ast.parse(inspect.getsource(modulo))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                assert all(not a.name.startswith("flet") for a in no.names)
            if isinstance(no, ast.ImportFrom):
                assert not (no.module or "").startswith("flet")
