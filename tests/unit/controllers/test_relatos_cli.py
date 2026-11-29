"""Testes da CLI de relatos com dependências substituídas (sem banco, Google ou SMTP)."""

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from app.config.configuracao import carregar_config
from app.controllers import relatos_cli

_RAIZ = Path(__file__).resolve().parents[3]


class _Conn:
    def __init__(self):
        self.fechada = False

    def close(self):
        self.fechada = True


@pytest.fixture
def _ambiente(monkeypatch):
    reg = {"chamadas": [], "envios": [], "itens": [], "conn": _Conn()}
    config = carregar_config({"EMAIL_DESTINATARIO": "a@x.com"})
    monkeypatch.setattr(relatos_cli, "carregar_config", lambda: config)
    monkeypatch.setattr(relatos_cli, "_hoje", lambda cfg: date(2026, 11, 29))

    def conectar(cfg):
        reg["chamadas"].append("conectar")
        return reg["conn"]

    def obter_servicos(cfg):
        reg["chamadas"].append("servicos")
        return ("tasks", "cal")

    def sincronizar(conn, servicos, cfg, agora=None):
        reg["chamadas"].append("sync")
        return {"tarefas": 1, "eventos": 2}

    def buscar_itens(conn, inicio, fim):
        reg["chamadas"].append("itens")
        reg["itens"].append((inicio, fim))
        return []

    def buscar_ata(conn, dia):
        reg["chamadas"].append("ata")
        return "<p>ata</p>"

    def enviar_relato(cfg, para, assunto, html):
        reg["chamadas"].append("enviar")
        reg["envios"].append((para, assunto, html))
        return True, "ok"

    def salvar_ata(*a, **k):  # pragma: no cover - não deve ser chamado
        raise AssertionError("salvar_ata chamado")

    for nome, fn in [("conectar", conectar), ("obter_servicos", obter_servicos),
                     ("sincronizar", sincronizar), ("buscar_itens", buscar_itens),
                     ("buscar_ata", buscar_ata), ("enviar_relato", enviar_relato)]:
        monkeypatch.setattr(relatos_cli, nome, fn)
    import app.services.email_service as envio
    monkeypatch.setattr(envio, "salvar_ata", salvar_ata)
    return reg


def _test_diario_padrao_sync_antes_e_envia(_ambiente):
    assert relatos_cli.main(["--periodo", "diario"]) == 0
    ch = _ambiente["chamadas"]
    assert ch.index("sync") < ch.index("itens")
    assert ch[-1] == "enviar"
    assert _ambiente["itens"] == [(date(2026, 11, 29), date(2026, 11, 29))]
    para, assunto, html = _ambiente["envios"][0]
    assert para == ["a@x.com"]
    assert "diário" in assunto.lower() or "diario" in assunto.lower()
    assert "ata" in html
    assert _ambiente["conn"].fechada


def _test_mensal_sem_data_usa_ontem(_ambiente):
    assert relatos_cli.main(["--periodo", "mensal", "--sem-sync"]) == 0
    assert "sync" not in _ambiente["chamadas"]
    assert "servicos" not in _ambiente["chamadas"]
    assert _ambiente["itens"] == [(date(2026, 11, 1), date(2026, 11, 30))]


def _test_data_e_para(_ambiente):
    rc = relatos_cli.main(["--periodo", "semanal", "--data", "2026-01-07",
                           "--para", "b@y.com", "--sem-sync"])
    assert rc == 0
    assert _ambiente["itens"] == [(date(2026, 1, 5), date(2026, 1, 11))]
    assert _ambiente["envios"][0][0] == ["b@y.com"]


def _test_simular_imprime_sem_enviar(_ambiente, capsys):
    assert relatos_cli.main(["--periodo", "diario", "--simular", "--sem-sync"]) == 0
    assert "enviar" not in _ambiente["chamadas"]
    assert "Relato di" in capsys.readouterr().out


def _test_subcomando_sync(_ambiente):
    assert relatos_cli.main(["sync"]) == 0
    assert "sync" in _ambiente["chamadas"]
    assert "itens" not in _ambiente["chamadas"]


def _test_erro_sync(_ambiente, monkeypatch, capsys):
    def falha(*a, **k):
        raise RuntimeError("google fora")

    monkeypatch.setattr(relatos_cli, "sincronizar", falha)
    assert relatos_cli.main(["--periodo", "diario"]) != 0
    assert "google fora" in capsys.readouterr().err
    assert "enviar" not in _ambiente["chamadas"]


def _test_erro_banco(_ambiente, monkeypatch, capsys):
    def falha(cfg):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(relatos_cli, "conectar", falha)
    assert relatos_cli.main(["--periodo", "diario", "--sem-sync"]) != 0
    assert "banco fora" in capsys.readouterr().err


def _test_erro_smtp(_ambiente, monkeypatch, capsys):
    monkeypatch.setattr(relatos_cli, "enviar_relato", lambda *a: (False, "smtp recusou"))
    assert relatos_cli.main(["--periodo", "diario", "--sem-sync"]) != 0
    assert "smtp recusou" in capsys.readouterr().err


def _test_sem_destinatario(_ambiente, monkeypatch, capsys):
    cfg = carregar_config({})
    monkeypatch.setattr(relatos_cli, "carregar_config", lambda: cfg)
    assert relatos_cli.main(["--periodo", "diario", "--sem-sync"]) != 0
    assert capsys.readouterr().err


def _test_argumentos_invalidos(_ambiente):
    assert relatos_cli.main(["--periodo", "x"]) != 0
    assert relatos_cli.main([]) != 0
    assert relatos_cli.main(["--periodo", "diario", "--data", "29/11/2026"]) != 0


def _test_executavel_como_modulo():
    r = subprocess.run([sys.executable, "-m", "app.controllers.relatos_cli", "--help"],
                       cwd=_RAIZ, capture_output=True, text=True)
    assert r.returncode == 0
    assert "--periodo" in r.stdout
