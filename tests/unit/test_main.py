from pathlib import Path

import flet as ft

from app import main as modulo
from app.config.configuracao import Config

_RAIZ = Path(__file__).resolve().parents[2]


class _Pagina:
    def __init__(self):
        self.title = None
        self.theme_mode = None
        self.navigation_bar = None
        self.adicionados = []
        self.atualizacoes = 0

    def add(self, *controles):
        self.adicionados.extend(controles)

    def clean(self):
        self.adicionados.clear()

    def update(self):
        self.atualizacoes += 1


def _config():
    return Config(
        db_host="h", db_port=5432, db_name="n", db_user="u", db_password="p",
        email_address="eu@x.com", email_app_password="s", destinatarios=["a@x.com"],
    )


def _preparar(monkeypatch):
    chamadas = {"conectar": 0, "dashboard": [], "metas": [], "relato": []}

    def _conectar(_config):
        chamadas["conectar"] += 1
        raise AssertionError("não deve conectar")

    def _dash(controller, sync=None):
        chamadas["dashboard"].append((controller, sync))
        return ft.Text("dash")

    def _metas(controller):
        chamadas["metas"].append(controller)
        return ft.Text("metas")

    def _relato(config):
        chamadas["relato"].append(config)
        return ft.Text("relato")

    monkeypatch.setattr(modulo, "carregar_config", _config)
    monkeypatch.setattr(modulo, "conectar", _conectar)
    monkeypatch.setattr(modulo, "construir_dashboard", _dash)
    monkeypatch.setattr(modulo, "construir_metas", _metas)
    monkeypatch.setattr(modulo, "construir_relato", _relato)
    return chamadas


def test_main_configura_pagina_e_adiciona_dashboard(monkeypatch):
    chamadas = _preparar(monkeypatch)
    pagina = _Pagina()
    modulo.main(pagina)

    assert pagina.title == "BeePlanner"
    assert pagina.theme_mode is not None
    assert isinstance(pagina.navigation_bar, ft.NavigationBar)
    assert len(pagina.navigation_bar.destinations) == 3
    assert [c.value for c in pagina.adicionados] == ["dash"]
    controller, sync = chamadas["dashboard"][0]
    assert isinstance(controller, modulo.DashboardController)
    assert isinstance(sync, modulo.SyncController)
    assert chamadas["conectar"] == 0


def test_navegacao_troca_view(monkeypatch):
    chamadas = _preparar(monkeypatch)
    pagina = _Pagina()
    modulo.main(pagina)
    barra = pagina.navigation_bar

    class _Evento:
        def __init__(self, indice):
            self.control = barra
            barra.selected_index = indice

    barra.on_change(_Evento(1))
    assert [c.value for c in pagina.adicionados] == ["metas"]
    assert isinstance(chamadas["metas"][0], modulo.MetaController)

    barra.on_change(_Evento(2))
    assert [c.value for c in pagina.adicionados] == ["relato"]
    assert chamadas["relato"][0].db_host == "h"
    assert chamadas["conectar"] == 0


def test_view_com_erro_mostra_mensagem(monkeypatch):
    _preparar(monkeypatch)

    def _falha(controller, sync=None):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(modulo, "construir_dashboard", _falha)
    pagina = _Pagina()
    modulo.main(pagina)
    assert "banco fora" in pagina.adicionados[0].value


def test_executar_chama_ft_app(monkeypatch):
    alvo = {}
    monkeypatch.setattr(modulo.ft, "app", lambda target: alvo.setdefault("t", target), raising=False)
    modulo.executar()
    assert alvo["t"] is modulo.main


def test_modulo_tem_guarda_main():
    fonte = (_RAIZ / "app" / "main.py").read_text(encoding="utf-8")
    assert 'if __name__ == "__main__":' in fonte
    assert "executar()" in fonte.split('if __name__ == "__main__":')[1]
