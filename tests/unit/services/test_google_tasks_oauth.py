import sys
import types

import pytest

from app.services import google_tasks_service
from app.config.configuracao import carregar_config


class _Creds:
    def __init__(self, valid=True, expired=False, refresh_token="r", conteudo="{}"):
        self.valid = valid
        self.expired = expired
        self.refresh_token = refresh_token
        self.conteudo = conteudo
        self.renovado = False

    def refresh(self, request):
        self.renovado = True
        self.valid = True
        self.conteudo = '{"renovado": true}'

    def to_json(self):
        return self.conteudo


@pytest.fixture
def _falsos(monkeypatch):
    monkeypatch.delenv("GOOGLE_CLIENT_SECRETS", raising=False)
    estado = {"salvo": None, "fluxo": [], "build": [], "escopos": None}

    credentials_mod = types.ModuleType("google.oauth2.credentials")

    class _Credentials:
        @staticmethod
        def from_authorized_user_file(caminho, escopos):
            estado["escopos"] = escopos
            return estado["salvo"]

    credentials_mod.Credentials = _Credentials

    requests_mod = types.ModuleType("google.auth.transport.requests")
    requests_mod.Request = lambda: "req"

    flow_mod = types.ModuleType("google_auth_oauthlib.flow")

    class _Fluxo:
        def run_local_server(self, port=0):
            estado["fluxo"].append("navegador")
            return _Creds(conteudo='{"novo": true}')

    class _InstalledAppFlow:
        @staticmethod
        def from_client_secrets_file(caminho, escopos):
            estado["fluxo"].append(("secrets", str(caminho), tuple(escopos)))
            return _Fluxo()

    flow_mod.InstalledAppFlow = _InstalledAppFlow

    discovery_mod = types.ModuleType("googleapiclient.discovery")

    def _build(nome, versao, credentials=None, cache_discovery=True):
        estado["build"].append((nome, versao))
        return f"{nome}-{versao}"

    discovery_mod.build = _build

    modulos = {
        "google": types.ModuleType("google"),
        "google.oauth2": types.ModuleType("google.oauth2"),
        "google.oauth2.credentials": credentials_mod,
        "google.auth": types.ModuleType("google.auth"),
        "google.auth.transport": types.ModuleType("google.auth.transport"),
        "google.auth.transport.requests": requests_mod,
        "google_auth_oauthlib": types.ModuleType("google_auth_oauthlib"),
        "google_auth_oauthlib.flow": flow_mod,
        "googleapiclient": types.ModuleType("googleapiclient"),
        "googleapiclient.discovery": discovery_mod,
    }
    for nome, mod in modulos.items():
        monkeypatch.setitem(sys.modules, nome, mod)
    return estado


def _cfg(tmp_path):
    return carregar_config({"GOOGLE_TOKEN_PATH": str(tmp_path / "sub" / "token.json")})


def _test_token_valido_nao_abre_navegador(_falsos, tmp_path):
    cfg = _cfg(tmp_path)
    cfg.google_token_path.parent.mkdir(parents=True)
    cfg.google_token_path.write_text("{}")
    _falsos["salvo"] = _Creds()
    tasks, calendar = google_tasks_service.obter_servicos(cfg)
    assert (tasks, calendar) == ("tasks-v1", "calendar-v3")
    assert _falsos["fluxo"] == []
    assert all("readonly" in e for e in _falsos["escopos"])


def _test_token_expirado_renova_e_regrava(_falsos, tmp_path):
    cfg = _cfg(tmp_path)
    cfg.google_token_path.parent.mkdir(parents=True)
    cfg.google_token_path.write_text("{}")
    creds = _Creds(valid=False, expired=True, refresh_token="r")
    _falsos["salvo"] = creds
    google_tasks_service.obter_servicos(cfg)
    assert creds.renovado
    assert _falsos["fluxo"] == []
    assert cfg.google_token_path.read_text() == '{"renovado": true}'


def _test_primeira_autorizacao_abre_navegador_e_salva(_falsos, tmp_path):
    cfg = _cfg(tmp_path)
    tasks, calendar = google_tasks_service.obter_servicos(cfg)
    assert "navegador" in _falsos["fluxo"]
    secrets = _falsos["fluxo"][0]
    assert all("readonly" in e for e in secrets[2])
    assert cfg.google_token_path.read_text() == '{"novo": true}'
    assert (tasks, calendar) == ("tasks-v1", "calendar-v3")


def _test_sem_refresh_token_reautoriza(_falsos, tmp_path):
    cfg = _cfg(tmp_path)
    cfg.google_token_path.parent.mkdir(parents=True)
    cfg.google_token_path.write_text("{}")
    _falsos["salvo"] = _Creds(valid=False, expired=True, refresh_token=None)
    google_tasks_service.obter_servicos(cfg)
    assert "navegador" in _falsos["fluxo"]
    assert cfg.google_token_path.read_text() == '{"novo": true}'
