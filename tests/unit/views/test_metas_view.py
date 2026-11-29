import flet as ft

from app.models.meta import Meta
from app.views.components.cartao_meta import cartao_meta
from app.views.metas.metas_view import construir_metas


def _linha(id_, eixo, titulo):
    return {
        "id": id_,
        "subcategoria_id": 1,
        "eixo_id": eixo,
        "frequencia_id": 2,
        "titulo": titulo,
        "total_dias_100": 100,
        "alvo_75_percent": 75,
        "frequencia": "Diária",
        "subcategoria": "Saúde",
    }


class _MetaFalso:
    def __init__(self):
        self.metas = [_linha(1, 1, "Correr"), _linha(2, 1, "Ler"), _linha(3, 2, "Meditar")]
        self.salvas = []
        self.mapas = []

    def listar(self):
        return list(self.metas)

    def salvar(self, meta):
        self.salvas.append(meta)
        return meta.id or 99

    def trocar_eixos(self, mapa):
        self.mapas.append(mapa)
        return 1


def _percorrer(controle):
    yield controle
    for attr in ("controls", "content"):
        filho = getattr(controle, attr, None)
        if filho is None:
            continue
        if isinstance(filho, list):
            for f in filho:
                yield from _percorrer(f)
        else:
            yield from _percorrer(filho)


def _por_data(raiz, data):
    return [c for c in _percorrer(raiz) if getattr(c, "data", None) == data]


def _textos(raiz):
    return " ".join(str(t.value) for t in _percorrer(raiz) if isinstance(t, ft.Text))


def test_cartao_meta_mostra_titulo_frequencia_e_progresso():
    meta = Meta(1, 1, 1, 2, "Correr", 100, 75)
    cartao = cartao_meta(meta, 0.5)
    assert isinstance(cartao, ft.Control)
    assert "Correr" in _textos(cartao)
    barras = [c for c in _percorrer(cartao) if isinstance(c, ft.ProgressBar)]
    assert len(barras) == 1 and barras[0].value == 0.5


def test_cartao_meta_limita_progresso():
    barras = [
        c for c in _percorrer(cartao_meta(Meta(1, 1, 1, 2, "X", 10, 8), 3.0))
        if isinstance(c, ft.ProgressBar)
    ]
    assert barras[0].value == 1.0


def test_um_cartao_por_meta_agrupado_por_eixo():
    raiz = construir_metas(_MetaFalso())
    assert isinstance(raiz, ft.Control)
    assert len(_por_data(raiz, "cartao_meta")) == 3
    textos = _textos(raiz)
    assert "Eixo 1" in textos and "Eixo 2" in textos
    assert "Correr" in textos and "Meditar" in textos


def test_salvar_envia_meta_ao_controller():
    ctrl = _MetaFalso()
    raiz = construir_metas(ctrl)
    campos = {c.data: c for c in _percorrer(raiz) if isinstance(c, ft.TextField)}
    campos["titulo"].value = "Nadar"
    campos["subcategoria_id"].value = "3"
    campos["eixo_id"].value = "2"
    campos["frequencia_id"].value = "1"
    campos["total_dias_100"].value = "50"
    campos["alvo_75_percent"].value = "38"
    _por_data(raiz, "salvar")[0].on_click(None)
    assert ctrl.salvas == [Meta(None, 3, 2, 1, "Nadar", 50, 38)]


def test_editar_preenche_formulario_e_salva_com_id():
    ctrl = _MetaFalso()
    raiz = construir_metas(ctrl)
    _por_data(raiz, "editar:2")[0].on_click(None)
    campos = {c.data: c for c in _percorrer(raiz) if isinstance(c, ft.TextField)}
    assert campos["titulo"].value == "Ler"
    _por_data(raiz, "salvar")[0].on_click(None)
    assert ctrl.salvas[0].id == 2


def test_salvar_invalido_nao_chama_controller():
    ctrl = _MetaFalso()
    raiz = construir_metas(ctrl)
    _por_data(raiz, "salvar")[0].on_click(None)
    assert ctrl.salvas == []


def test_trocar_eixos_chama_controller():
    ctrl = _MetaFalso()
    raiz = construir_metas(ctrl)
    campos = {c.data: c for c in _percorrer(raiz) if isinstance(c, ft.TextField)}
    campos["eixo_origem"].value = "1"
    campos["eixo_destino"].value = "3"
    _por_data(raiz, "trocar_eixos")[0].on_click(None)
    assert ctrl.mapas == [{1: 3}]
