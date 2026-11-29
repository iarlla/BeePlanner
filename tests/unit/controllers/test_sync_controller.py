"""Testes do SyncController com serviços e conexão substituídos."""

from app.controllers import sync_controller as sc


class _ConexaoFalsa:
    def __init__(self):
        self.fechada = False

    def close(self):
        self.fechada = True


def test_sincronizar_agora_sucesso(monkeypatch):
    conn = _ConexaoFalsa()
    monkeypatch.setattr(sc, "obter_servicos", lambda config: ("t", "c"))
    chamadas = []

    def sincronizar(c, servicos, config):
        chamadas.append((c, servicos, config))
        return {"google_tasks": 3, "google_calendar": 2, "checkins": 1}

    monkeypatch.setattr(sc, "sincronizar", sincronizar)
    ok, msg = sc.SyncController("cfg", lambda: conn).sincronizar_agora()
    assert ok is True
    assert "3" in msg and "2" in msg and "1" in msg
    assert chamadas == [(conn, ("t", "c"), "cfg")]
    assert conn.fechada


def test_sincronizar_agora_erro_no_sync_nao_propaga(monkeypatch):
    conn = _ConexaoFalsa()
    monkeypatch.setattr(sc, "obter_servicos", lambda config: ("t", "c"))

    def falha(c, servicos, config):
        raise RuntimeError("rede caiu")

    monkeypatch.setattr(sc, "sincronizar", falha)
    ok, msg = sc.SyncController("cfg", lambda: conn).sincronizar_agora()
    assert ok is False
    assert "rede caiu" in msg
    assert conn.fechada


def test_sincronizar_agora_erro_na_conexao_nao_propaga(monkeypatch):
    def fabrica():
        raise OSError("sem banco")

    ok, msg = sc.SyncController("cfg", fabrica).sincronizar_agora()
    assert ok is False and "sem banco" in msg


def test_sincronizar_agora_erro_no_oauth_nao_propaga(monkeypatch):
    conn = _ConexaoFalsa()

    def falha(config):
        raise FileNotFoundError("token ausente")

    monkeypatch.setattr(sc, "obter_servicos", falha)
    ok, msg = sc.SyncController("cfg", lambda: conn).sincronizar_agora()
    assert ok is False and "token ausente" in msg
    assert conn.fechada


