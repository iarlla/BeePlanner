"""Testes do MetaController com models substituídos por monkeypatch."""

import pytest

from app.controllers import meta_controller as mc
from app.models.frequencia import Frequencia
from app.models.meta import Meta
from app.models.subcategoria import Subcategoria


class _ConexaoFalsa:
    def __init__(self):
        self.commits = 0
        self.rollbacks = 0
        self.fechada = False

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1

    def close(self):
        self.fechada = True


def _fabrica():
    conexoes = []

    def fabrica():
        c = _ConexaoFalsa()
        conexoes.append(c)
        return c

    return fabrica, conexoes


_META = Meta(None, 2, 1, 3, "Ler", 100, 75)


def test_listar_junta_frequencia_e_subcategoria(monkeypatch):
    monkeypatch.setattr(mc, "listar_metas", lambda conn: [Meta(7, 2, 1, 3, "Ler", 100, 75)])
    monkeypatch.setattr(mc, "listar_frequencias", lambda conn: [Frequencia(3, "Diária", "dia")])
    monkeypatch.setattr(mc, "listar_subcategorias", lambda conn: [Subcategoria(2, "Leitura", "Mente")])
    fabrica, conexoes = _fabrica()
    metas = mc.MetaController(fabrica).listar()
    assert metas[0]["id"] == 7
    assert metas[0]["frequencia"] == "Diária"
    assert metas[0]["subcategoria"] == "Leitura"
    assert conexoes[0].fechada


def test_salvar_faz_commit_e_fecha(monkeypatch):
    monkeypatch.setattr(mc, "salvar_meta", lambda conn, meta: 9)
    fabrica, conexoes = _fabrica()
    assert mc.MetaController(fabrica).salvar(_META) == 9
    assert conexoes[0].commits == 1 and conexoes[0].rollbacks == 0
    assert conexoes[0].fechada


def test_salvar_faz_rollback_em_erro(monkeypatch):
    def falha(conn, meta):
        raise RuntimeError("x")

    monkeypatch.setattr(mc, "salvar_meta", falha)
    fabrica, conexoes = _fabrica()
    with pytest.raises(RuntimeError):
        mc.MetaController(fabrica).salvar(_META)
    assert conexoes[0].rollbacks == 1 and conexoes[0].commits == 0
    assert conexoes[0].fechada


def test_trocar_eixos_delega_a_aplicar_de_para(monkeypatch):
    chamadas = []

    def falso(conn, mapa):
        chamadas.append(mapa)
        return 4

    monkeypatch.setattr(mc, "aplicar_de_para", falso)
    fabrica, conexoes = _fabrica()
    assert mc.MetaController(fabrica).trocar_eixos({1: 2}) == 4
    assert chamadas == [{1: 2}]
    assert conexoes[0].fechada


def test_nao_importa_flet():
    import inspect

    assert "flet" not in inspect.getsource(mc)
