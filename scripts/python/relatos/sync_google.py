"""Sincronização Google Tasks e Calendar para o PostgreSQL.

Substitui scripts/apps_script/google_tasks_sync.gs. As bibliotecas Google
só são importadas de forma tardia (ver relatos.google_api).
"""
from __future__ import annotations

from datetime import date, datetime, time
from zoneinfo import ZoneInfo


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
