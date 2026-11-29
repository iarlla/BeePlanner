import importlib
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from app.config.configuracao import Config, carregar_config


def _test_destinatarios_separados_por_virgula():
    cfg = carregar_config({"EMAIL_DESTINATARIO": "a@x, b@y"})
    assert cfg.destinatarios == ["a@x", "b@y"]


def _test_destinatarios_fallback_default():
    cfg = carregar_config({"EMAIL_DEFAULT_DESTINATARY": "c@z"})
    assert cfg.destinatarios == ["c@z"]


def _test_padroes_tz_e_calendarios():
    cfg = carregar_config({})
    assert cfg.tz_relato == ZoneInfo("America/Sao_Paulo")
    assert cfg.google_calendarios == ["primary"]
    assert isinstance(cfg, Config)


def _test_calendarios_e_tz_customizados():
    cfg = carregar_config({"GOOGLE_CALENDARIOS": "primary, x@group", "TZ_RELATO": "UTC"})
    assert cfg.google_calendarios == ["primary", "x@group"]
    assert cfg.tz_relato == ZoneInfo("UTC")


def _test_db_e_token():
    cfg = carregar_config({"DB_HOST": "h", "DB_PORT": "6543", "DB_NAME": "n",
                           "DB_USER": "u", "DB_PASSWORD": "p", "GOOGLE_TOKEN_PATH": "/t/tok.json"})
    assert (cfg.db_host, cfg.db_port, cfg.db_name, cfg.db_user, cfg.db_password) == ("h", 6543, "n", "u", "p")
    assert cfg.google_token_path == Path("/t/tok.json")


def _test_config_imutavel():
    cfg = carregar_config({})
    try:
        cfg.db_host = "x"
    except Exception:
        return
    raise AssertionError("Config deveria ser congelada")


def _test_banco_importa_sem_psycopg2(monkeypatch):
    monkeypatch.setitem(sys.modules, "psycopg2", None)
    sys.modules.pop("app.models.banco", None)
    banco = importlib.import_module("app.models.banco")
    assert callable(banco.conectar)


def _test_conectar_usa_credenciais(monkeypatch):
    chamadas = {}

    class _Fake:
        @staticmethod
        def connect(**kw):
            chamadas.update(kw)
            return "conn"

    monkeypatch.setitem(sys.modules, "psycopg2", _Fake)
    from app.models.banco import conectar

    cfg = carregar_config({"DB_HOST": "h", "DB_PORT": "1", "DB_NAME": "n", "DB_USER": "u", "DB_PASSWORD": "p"})
    assert conectar(cfg) == "conn"
    assert chamadas == {"host": "h", "port": 1, "dbname": "n", "user": "u", "password": "p"}
