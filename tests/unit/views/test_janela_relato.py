import ast
import subprocess
import sys
from datetime import date
from pathlib import Path

import flet as ft

from app.config.configuracao import Config
from app.views import janela_relato

_RAIZ = Path(__file__).resolve().parents[3]


def _config():
    return Config(
        db_host="h", db_port=5432, db_name="n", db_user="u", db_password="p",
        email_address="eu@x.com", email_app_password="s", destinatarios=["a@x.com", "b@x.com"],
    )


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
    return [c for c in _percorrer(raiz) if getattr(c, "data", None) == data][0]


class _Conn:
    def __init__(self):
        self.fechada = False

    def close(self):
        self.fechada = True


def _preparar_env(monkeypatch):
    chamadas = {"ata": [], "email": [], "preparar": []}

    def _preparar(config, tipo):
        chamadas["preparar"].append(tipo)
        return f"<p>{tipo}</p>", f"Relato {tipo}", date(2026, 11, 29)

    def _com_ata(conn, config, para, assunto, html, dia):
        chamadas["ata"].append((para, assunto, html, dia))
        return True, "enviado"

    def _email(config, para, assunto, html):
        chamadas["email"].append((para, assunto, html))

    monkeypatch.setattr(janela_relato, "_preparar", _preparar)
    monkeypatch.setattr(janela_relato, "enviar_com_ata", _com_ata)
    monkeypatch.setattr(janela_relato, "enviar_email", _email)
    monkeypatch.setattr(janela_relato, "conectar", lambda config: _Conn())
    return chamadas


def test_construir_relato_preenche_campos(monkeypatch):
    _preparar_env(monkeypatch)
    raiz = janela_relato.construir_relato(_config())
    assert isinstance(raiz, ft.Control)
    assert _por_data(raiz, "tipo").value == "diario"
    assert _por_data(raiz, "para").value == "a@x.com, b@x.com"
    assert _por_data(raiz, "assunto").value == "Relato diario"
    html = _por_data(raiz, "html")
    assert html.value == "<p>diario</p>"
    assert html.multiline
    assert _por_data(raiz, "enviar") is not None


def test_diario_envia_com_ata(monkeypatch):
    chamadas = _preparar_env(monkeypatch)
    raiz = janela_relato.construir_relato(_config())
    _por_data(raiz, "html").value = "<p>editado</p>"
    _por_data(raiz, "enviar").on_click(None)
    assert chamadas["ata"] == [(["a@x.com", "b@x.com"], "Relato diario", "<p>editado</p>", date(2026, 11, 29))]
    assert chamadas["email"] == []
    assert "enviado" in _por_data(raiz, "status").value


def test_semanal_envia_sem_ata(monkeypatch):
    chamadas = _preparar_env(monkeypatch)
    raiz = janela_relato.construir_relato(_config())
    tipo = _por_data(raiz, "tipo")
    tipo.value = "semanal"
    tipo.on_select(None)
    assert _por_data(raiz, "html").value == "<p>semanal</p>"
    _por_data(raiz, "para").value = "c@x.com"
    _por_data(raiz, "enviar").on_click(None)
    assert chamadas["email"] == [(["c@x.com"], "Relato semanal", "<p>semanal</p>")]
    assert chamadas["ata"] == []


def test_campos_vazios_nao_envia(monkeypatch):
    chamadas = _preparar_env(monkeypatch)
    raiz = janela_relato.construir_relato(_config())
    _por_data(raiz, "para").value = "  "
    _por_data(raiz, "enviar").on_click(None)
    assert chamadas["ata"] == [] and chamadas["email"] == []
    assert _por_data(raiz, "status").value


def test_falha_no_email_mostra_erro(monkeypatch):
    _preparar_env(monkeypatch)

    def _falha(config, para, assunto, html):
        raise RuntimeError("smtp fora")

    monkeypatch.setattr(janela_relato, "enviar_email", _falha)
    raiz = janela_relato.construir_relato(_config())
    tipo = _por_data(raiz, "tipo")
    tipo.value = "mensal"
    tipo.on_select(None)
    _por_data(raiz, "enviar").on_click(None)
    assert "smtp fora" in _por_data(raiz, "status").value


def test_abrir_janela_usa_flet(monkeypatch):
    chamadas = []
    monkeypatch.setattr(janela_relato.ft, "run", lambda alvo, **kw: chamadas.append(alvo))
    janela_relato.abrir_janela(_config())
    assert len(chamadas) == 1 and callable(chamadas[0])


def test_sem_tkinter_em_app_e_scripts():
    for pasta in ("app", "scripts"):
        for arq in (_RAIZ / pasta).rglob("*.py"):
            assert "tkinter" not in arq.read_text(encoding="utf-8"), arq


def test_importar_nao_abre_janela():
    codigo = "import sys; import app.views.janela_relato; assert 'tkinter' not in sys.modules"
    subprocess.run([sys.executable, "-c", codigo], cwd=_RAIZ, check=True, timeout=60)


def test_agenda_email_so_chama_abrir_janela():
    arvore = ast.parse((_RAIZ / "scripts/python/agenda_email.py").read_text(encoding="utf-8"))
    funcoes = [n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)]
    assert funcoes == []
    assert "abrir_janela()" in ast.unparse(arvore)
