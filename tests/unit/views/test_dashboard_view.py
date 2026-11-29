import flet as ft
import flet.canvas as cv

from app.views.dashboard.dashboard_view import construir_dashboard


class _DashFalso:
    def __init__(self, n_eixos=4):
        self.n = n_eixos
        self.anos = []

    def resumo(self, ano):
        self.anos.append(ano)
        eixos = [
            {"eixo_id": i + 1, "checkins": i, "alvo": 10, "percentual": i / 10}
            for i in range(self.n)
        ]
        return {
            "ano": ano,
            "eixos": eixos,
            "total_checkins": 6,
            "total_alvo": 40,
            "percentual": 0.15,
            "roda_valida": 3 <= self.n <= 12,
        }


class _SyncFalso:
    def __init__(self):
        self.chamadas = 0

    def sincronizar_agora(self):
        self.chamadas += 1
        return True, "Sincronizado (tarefas: 2)"


def _percorrer(controle):
    yield controle
    for attr in ("controls", "content", "shapes"):
        filho = getattr(controle, attr, None)
        if filho is None:
            continue
        if isinstance(filho, list):
            for f in filho:
                yield from _percorrer(f)
        else:
            yield from _percorrer(filho)


def _todos(controle, tipo):
    return [c for c in _percorrer(controle) if isinstance(c, tipo)]


def test_monta_roda_com_valores_do_controller():
    dash = _DashFalso(4)
    raiz = construir_dashboard(dash)
    assert isinstance(raiz, ft.Control)
    assert dash.anos, "deve consultar o resumo do ano"
    canvas = _todos(raiz, cv.Canvas)
    assert len(canvas) == 1
    # 4 eixos + teia + polígono de progresso
    assert len(canvas[0].shapes) == 4 + 2


def test_roda_invalida_mostra_aviso_sem_canvas():
    raiz = construir_dashboard(_DashFalso(2))
    assert not _todos(raiz, cv.Canvas)
    textos = " ".join(str(t.value) for t in _todos(raiz, ft.Text))
    assert "3" in textos and "12" in textos


def test_mostra_totais_e_cartoes_por_eixo():
    raiz = construir_dashboard(_DashFalso(3))
    textos = " ".join(str(t.value) for t in _todos(raiz, ft.Text))
    assert "6 / 40" in textos
    assert "15%" in textos
    assert _todos(raiz, ft.ProgressBar).__len__() == 3


def test_sem_sync_nao_tem_botao():
    raiz = construir_dashboard(_DashFalso(3))
    assert not [b for b in _percorrer(raiz) if getattr(b, "data", None) == "sync"]


def test_botao_sync_chama_controller_e_mostra_mensagem():
    sync = _SyncFalso()
    raiz = construir_dashboard(_DashFalso(3), sync)
    botoes = [b for b in _percorrer(raiz) if getattr(b, "data", None) == "sync"]
    assert len(botoes) == 1
    botoes[0].on_click(None)
    assert sync.chamadas == 1
    textos = [t.value for t in _todos(raiz, ft.Text)]
    assert "Sincronizado (tarefas: 2)" in textos
