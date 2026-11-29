"""Orquestração do sync com serviços Google e conexão falsos."""
from datetime import date as _date
from datetime import datetime as _datetime
from datetime import timezone as _timezone
from zoneinfo import ZoneInfo as _ZoneInfo

import pytest as _pytest

from app.models import gravacao as _gravacao
from app.services import google_tasks_service as _sync
from app.config.configuracao import Config as _Config

_TZ = _ZoneInfo("America/Sao_Paulo")
_AGORA = _datetime(2026, 5, 10, 12, 0, tzinfo=_TZ)


class _Req:
    def __init__(self, resposta):
        self._resposta = resposta

    def execute(self):
        if isinstance(self._resposta, Exception):
            raise self._resposta
        return self._resposta


class _Recurso:
    """Simula um recurso paginado: `paginas` é uma função(kwargs) -> lista de respostas."""

    def __init__(self, nome, chamadas, respostas):
        self._nome = nome
        self._chamadas = chamadas
        self._respostas = respostas

    def list(self, **kwargs):
        self._chamadas.append((self._nome, kwargs))
        chave = kwargs.get("tasklist") or kwargs.get("calendarId") or ""
        paginas = self._respostas[chave]
        indice = int(kwargs.get("pageToken") or 0)
        return _Req(paginas[indice])


class _Tasks:
    def __init__(self, listas, tarefas):
        self.chamadas = []
        self._listas = listas
        self._tarefas = tarefas

    def tasklists(self):
        return _Recurso("tasklists", self.chamadas, {"": self._listas})

    def tasks(self):
        return _Recurso("tasks", self.chamadas, self._tarefas)


class _Calendar:
    def __init__(self, eventos):
        self.chamadas = []
        self._eventos = eventos

    def events(self):
        return _Recurso("events", self.chamadas, self._eventos)


class _Conn:
    def __init__(self):
        self.commits = 0
        self.rollbacks = 0

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


@_pytest.fixture
def _grav(monkeypatch):
    estado = {"marcadores": {}, "gravados": {}, "itens": [], "checkins": []}

    def _upsert(conn, itens):
        estado["itens"].extend(itens)
        return len(itens)

    def _checkins(conn, itens):
        estado["checkins"].extend(itens)
        return sum(1 for i in itens if i["tipo"] == "tarefa" and i["status"] == "concluida")

    monkeypatch.setattr(_gravacao, "upsert_itens", _upsert)
    monkeypatch.setattr(_gravacao, "registrar_checkins", _checkins)
    monkeypatch.setattr(_gravacao, "ler_marcador", lambda conn, f: estado["marcadores"].get(f))
    monkeypatch.setattr(_gravacao, "gravar_marcador",
                        lambda conn, f, v: estado["gravados"].__setitem__(f, v))
    return estado


def _config(calendarios=("primary",)):
    return _Config(db_host="h", db_port=1, db_name="d", db_user="u", db_password="p",
                   email_address="", email_app_password="", tz_relato=_TZ,
                   google_calendarios=list(calendarios))


def _servicos():
    tasks = _Tasks(
        listas=[{"items": [{"id": "L1"}], "nextPageToken": "1"}, {"items": [{"id": "L2"}]}],
        tarefas={
            "L1": [
                {"items": [{"id": "t1", "title": "Ler", "status": "completed",
                            "due": "2026-03-10T00:00:00.000Z",
                            "completed": "2026-03-10T10:00:00.000Z"}],
                 "nextPageToken": "1"},
                {"items": [{"id": "t2", "title": "Apagada", "status": "needsAction",
                            "deleted": True, "due": "2026-03-11T00:00:00.000Z"}]},
            ],
            "L2": [{}],
        },
    )
    calendar = _Calendar({
        "primary": [
            {"items": [{"id": "e1", "summary": "Reunião", "status": "confirmed",
                        "start": {"dateTime": "2026-03-01T10:00:00-03:00"},
                        "end": {"dateTime": "2026-03-01T11:00:00-03:00"}}],
             "nextPageToken": "1"},
            {"items": [{"id": "e2", "status": "cancelled",
                        "updated": "2026-04-02T15:00:00.000Z"}]},
        ],
    })
    return tasks, calendar


def _test_primeira_carga_desde_1_de_janeiro_e_paginacao(_grav):
    tasks, calendar = _servicos()
    conn = _Conn()
    contagens = _sync.sincronizar(conn, (tasks, calendar), _config(), agora=_AGORA)

    inicio_ano = _datetime(2026, 1, 1, tzinfo=_TZ).isoformat()
    chamadas_tasks = [k for n, k in tasks.chamadas if n == "tasks"]
    assert {k["tasklist"] for k in chamadas_tasks} == {"L1", "L2"}
    assert len([n for n, _ in tasks.chamadas if n == "tasklists"]) == 2
    assert len(chamadas_tasks) == 3
    for k in chamadas_tasks:
        assert k["showCompleted"] is True
        assert k["showHidden"] is True
        assert k["showDeleted"] is True
        assert k["updatedMin"] == inicio_ano
    assert len(calendar.chamadas) == 2
    for _, k in calendar.chamadas:
        assert k["calendarId"] == "primary"
        assert k["singleEvents"] is True
        assert k["showDeleted"] is True
        assert k["timeMin"] == inicio_ano
        assert "updatedMin" not in k

    ids = {i["id_externo"] for i in _grav["itens"]}
    assert ids == {"t1", "t2", "e1", "e2"}
    assert contagens["google_tasks"] == 2
    assert contagens["google_calendar"] == 2
    assert contagens["checkins"] == 1
    assert _grav["gravados"] == {"google_tasks": _AGORA, "google_calendar": _AGORA}
    assert conn.commits == 1 and conn.rollbacks == 0


def _test_incremental_usa_marcador(_grav):
    marcador = _datetime(2026, 4, 1, 3, 0, tzinfo=_timezone.utc)
    _grav["marcadores"].update({"google_tasks": marcador, "google_calendar": marcador})
    tasks, calendar = _servicos()
    _sync.sincronizar(_Conn(), (tasks, calendar), _config(), agora=_AGORA)

    for n, k in tasks.chamadas:
        if n == "tasks":
            assert k["updatedMin"] == marcador.isoformat()
    for _, k in calendar.chamadas:
        assert k["updatedMin"] == marcador.isoformat()
        assert "timeMin" not in k


def _test_cancelado_e_apagada_chegam_como_cancelada(_grav):
    tasks, calendar = _servicos()
    _sync.sincronizar(_Conn(), (tasks, calendar), _config(), agora=_AGORA)
    por_id = {i["id_externo"]: i for i in _grav["itens"]}
    assert por_id["t2"]["status"] == "cancelada"
    assert por_id["t2"]["origem"] == "google_tasks"
    assert por_id["e2"]["status"] == "cancelada"
    assert por_id["e2"]["origem"] == "google_calendar"
    assert por_id["e2"]["data"] == _date(2026, 4, 2)
    assert por_id["t1"]["status"] == "concluida"
    assert por_id["e1"]["status"] == "concluida"


def _test_erro_faz_rollback_e_nao_grava_marcador(_grav):
    tasks, _ = _servicos()
    calendar = _Calendar({"primary": [RuntimeError("falhou")]})
    conn = _Conn()
    with _pytest.raises(RuntimeError):
        _sync.sincronizar(conn, (tasks, calendar), _config(), agora=_AGORA)
    assert conn.rollbacks == 1 and conn.commits == 0
    assert _grav["gravados"] == {}


def _test_varias_agendas(_grav):
    tasks, _ = _servicos()
    calendar = _Calendar({
        "a": [{"items": [{"id": "x", "status": "cancelled"}]}],
        "b": [{"items": []}],
    })
    contagens = _sync.sincronizar(_Conn(), (tasks, calendar), _config(("a", "b")), agora=_AGORA)
    assert [k["calendarId"] for _, k in calendar.chamadas] == ["a", "b"]
    assert contagens["google_calendar"] == 1


def _test_sync_nao_importa_google():
    fonte = open(_sync.__file__, encoding="utf-8").read()
    for linha in fonte.splitlines():
        if not linha.startswith((" ", "\t")):
            assert "googleapiclient" not in linha and "google." not in linha
    assert "DELETE" not in fonte


def _test_modulo_unificado_expoe_oauth_e_sync():
    assert callable(_sync.obter_servicos)
    assert callable(_sync.sincronizar)
