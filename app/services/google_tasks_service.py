"""OAuth de app instalado e sincronização Google Tasks e Calendar para o PostgreSQL.

Substitui scripts/apps_script/google_tasks_sync.gs. As bibliotecas do Google
(auth, oauthlib e discovery) são importadas só dentro de obter_servicos, para que importar
este módulo não exija as libs instaladas. O token fica em
config.google_token_path (fora do git); o client secret do app instalado é lido
de GOOGLE_CLIENT_SECRETS ou, se ausente, de `client_secret.json` no mesmo
diretório do token.
"""
from __future__ import annotations

import os
from datetime import date, datetime, time
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from app.models import gravacao as _gravacao
from app.config.configuracao import Config

_FONTE_TASKS = "google_tasks"
_FONTE_CALENDAR = "google_calendar"

_ESCOPOS = [
    "https://www.googleapis.com/auth/tasks.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
]


def _caminho_client_secrets(config: Config) -> Path:
    env = os.environ.get("GOOGLE_CLIENT_SECRETS")
    if env:
        return Path(env).expanduser()
    return Path(config.google_token_path).parent / "client_secret.json"


def obter_servicos(config: Config) -> tuple[Any, Any]:
    """Carrega/renova o token (abre o navegador só na 1a vez) e devolve (tasks v1, calendar v3)."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token = Path(config.google_token_path)
    creds = None
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token), _ESCOPOS)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            fluxo = InstalledAppFlow.from_client_secrets_file(
                str(_caminho_client_secrets(config)), _ESCOPOS
            )
            creds = fluxo.run_local_server(port=0)
        token.parent.mkdir(parents=True, exist_ok=True)
        token.write_text(creds.to_json())

    tasks = build("tasks", "v1", credentials=creds, cache_discovery=False)
    calendar = build("calendar", "v3", credentials=creds, cache_discovery=False)
    return tasks, calendar


def normalizar_titulo(titulo: str) -> str:
    """Trim nas pontas e casefold, para casar com dim_metas.titulo."""
    return (titulo or "").strip().casefold()


def _ler_instante(texto: str | None) -> datetime | None:
    if not texto:
        return None
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


def _parte_data(texto: str) -> date:
    return date.fromisoformat(texto[:10])


def mapear_tarefa(tarefa: dict, lista_id: str) -> dict:
    """Converte um item da API Tasks em linha de fact_itens_agenda."""
    concluida = tarefa.get("status") == "completed"
    concluida_em = _ler_instante(tarefa.get("completed")) if concluida else None
    # Prazo do Tasks: só a parte de data, sem converter fuso.
    bruto = tarefa.get("due") or tarefa.get("completed") or tarefa.get("updated")
    return {
        "origem": "google_tasks",
        "id_externo": tarefa["id"],
        "tipo": "tarefa",
        "titulo": (tarefa.get("title") or "").strip(),
        "data": _parte_data(bruto),
        "inicio": None,
        "fim": None,
        "status": "concluida" if concluida else "pendente",
        "concluida_em": concluida_em,
    }


def mapear_evento(evento: dict, calendario_id: str, tz: ZoneInfo, agora: datetime) -> dict:
    """Converte uma ocorrência do Calendar em linha de fact_itens_agenda."""
    inicio_raw = evento.get("start") or {}
    fim_raw = evento.get("end") or {}
    if "dateTime" in inicio_raw:
        inicio = _ler_instante(inicio_raw["dateTime"])
        fim = _ler_instante(fim_raw.get("dateTime")) or inicio
        data = inicio.astimezone(tz).date()
        termino = fim
    else:
        inicio = fim = None
        data = date.fromisoformat(inicio_raw["date"])
        fim_data = date.fromisoformat(fim_raw["date"]) if fim_raw.get("date") else data
        if fim_data <= data:
            fim_data = date.fromordinal(data.toordinal() + 1)
        termino = datetime.combine(fim_data, time.min, tzinfo=tz)

    if evento.get("status") == "cancelled":
        status = "cancelada"
    elif agora >= termino:
        status = "concluida"
    else:
        status = "pendente"

    return {
        "origem": "google_calendar",
        "id_externo": evento["id"],
        "tipo": "evento",
        "titulo": (evento.get("summary") or "").strip(),
        "data": data,
        "inicio": inicio,
        "fim": fim,
        "status": status,
        "concluida_em": None,
    }


def _paginar(metodo, **kwargs) -> list[dict]:
    """Chama metodo(**kwargs).execute() seguindo nextPageToken até acabar."""
    itens: list[dict] = []
    token = None
    while True:
        args = dict(kwargs)
        if token:
            args["pageToken"] = token
        resposta = metodo(**args).execute() or {}
        itens.extend(resposta.get("items") or [])
        token = resposta.get("nextPageToken")
        if not token:
            return itens


def _evento_cancelado_sem_horario(evento: dict, calendario_id: str, tz: ZoneInfo,
                                  agora: datetime) -> dict:
    # No incremental o Calendar devolve cancelados só com id/status: nunca descartar.
    original = evento.get("originalStartTime") or {}
    if original.get("dateTime"):
        data = _ler_instante(original["dateTime"]).astimezone(tz).date()
    elif original.get("date"):
        data = date.fromisoformat(original["date"])
    elif evento.get("updated"):
        data = _ler_instante(evento["updated"]).astimezone(tz).date()
    else:
        data = agora.astimezone(tz).date()
    return {
        "origem": _FONTE_CALENDAR,
        "id_externo": evento["id"],
        "tipo": "evento",
        "titulo": (evento.get("summary") or "").strip(),
        "data": data,
        "inicio": None,
        "fim": None,
        "status": "cancelada",
        "concluida_em": None,
    }


def _coletar_tarefas(servico, desde: str) -> list[dict]:
    linhas: list[dict] = []
    for lista in _paginar(servico.tasklists().list, maxResults=100):
        tarefas = _paginar(servico.tasks().list, tasklist=lista["id"], maxResults=100,
                           showCompleted=True, showHidden=True, showDeleted=True,
                           updatedMin=desde)
        for tarefa in tarefas:
            linha = mapear_tarefa(tarefa, lista["id"])
            if tarefa.get("deleted"):
                linha["status"] = "cancelada"
                linha["concluida_em"] = None
            linhas.append(linha)
    return linhas


def _coletar_eventos(servico, calendarios: list[str], filtro: dict, tz: ZoneInfo,
                     agora: datetime) -> list[dict]:
    linhas: list[dict] = []
    for calendario_id in calendarios:
        eventos = _paginar(servico.events().list, calendarId=calendario_id,
                           singleEvents=True, showDeleted=True, maxResults=2500, **filtro)
        for evento in eventos:
            inicio = evento.get("start") or {}
            if evento.get("status") == "cancelled" and not (
                    inicio.get("dateTime") or inicio.get("date")):
                linhas.append(_evento_cancelado_sem_horario(evento, calendario_id, tz, agora))
            else:
                linhas.append(mapear_evento(evento, calendario_id, tz, agora))
    return linhas


def sincronizar(conn, servicos: tuple[Any, Any], config: Config,
                agora: datetime | None = None) -> dict[str, int]:
    """Sincroniza Google Tasks e Calendar no banco numa transação.

    1a carga desde 1/jan do ano de `agora`; depois incremental pelo marcador
    de cada fonte. Cancelados/apagados são gravados como `cancelada`, nunca
    descartados. Devolve contagens por origem e de check-ins.
    """
    tasks, calendar = servicos
    tz = config.tz_relato
    agora = agora or datetime.now(tz)
    inicio_ano = datetime(agora.astimezone(tz).year, 1, 1, tzinfo=tz).isoformat()
    try:
        marcador_tasks = _gravacao.ler_marcador(conn, _FONTE_TASKS)
        marcador_cal = _gravacao.ler_marcador(conn, _FONTE_CALENDAR)

        desde_tasks = marcador_tasks.isoformat() if marcador_tasks else inicio_ano
        tarefas = _coletar_tarefas(tasks, desde_tasks)

        filtro = ({"updatedMin": marcador_cal.isoformat()} if marcador_cal
                  else {"timeMin": inicio_ano})
        eventos = _coletar_eventos(calendar, list(config.google_calendarios), filtro, tz, agora)

        n_tarefas = _gravacao.upsert_itens(conn, tarefas)
        n_eventos = _gravacao.upsert_itens(conn, eventos)
        n_checkins = _gravacao.registrar_checkins(conn, tarefas)

        _gravacao.gravar_marcador(conn, _FONTE_TASKS, agora)
        _gravacao.gravar_marcador(conn, _FONTE_CALENDAR, agora)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return {_FONTE_TASKS: n_tarefas, _FONTE_CALENDAR: n_eventos, "checkins": n_checkins}
