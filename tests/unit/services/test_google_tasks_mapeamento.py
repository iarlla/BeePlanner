from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from app.services import google_tasks_service
from app.services.google_tasks_service import mapear_evento, mapear_tarefa, normalizar_titulo

TZ = ZoneInfo("America/Sao_Paulo")


def _test_tarefa_pendente_com_prazo_sem_converter_fuso():
    linha = mapear_tarefa({"id": "t1", "title": "Ler", "status": "needsAction",
                           "due": "2026-03-10T00:00:00.000Z"}, "lista1")
    assert linha["origem"] == "google_tasks"
    assert linha["tipo"] == "tarefa"
    assert linha["id_externo"] == "t1"
    assert linha["titulo"] == "Ler"
    assert linha["data"] == date(2026, 3, 10)
    assert linha["status"] == "pendente"
    assert linha["concluida_em"] is None
    assert linha["inicio"] is None and linha["fim"] is None


def _test_tarefa_concluida():
    linha = mapear_tarefa({"id": "t2", "title": "X", "status": "completed",
                           "due": "2026-03-10T00:00:00.000Z",
                           "completed": "2026-03-11T02:30:00.000Z"}, "lista1")
    assert linha["status"] == "concluida"
    assert linha["concluida_em"] == datetime(2026, 3, 11, 2, 30, tzinfo=timezone.utc)
    assert linha["data"] == date(2026, 3, 10)


def _test_evento_cancelado():
    agora = datetime(2026, 3, 1, tzinfo=timezone.utc)
    linha = mapear_evento({"id": "e1", "status": "cancelled", "summary": "R",
                           "start": {"dateTime": "2026-03-10T10:00:00-03:00"},
                           "end": {"dateTime": "2026-03-10T11:00:00-03:00"}}, "primary", TZ, agora)
    assert linha["status"] == "cancelada"


def _test_evento_com_horario_data_local_e_status():
    ev = {"id": "e2", "status": "confirmed", "summary": "Reunião",
          "start": {"dateTime": "2026-03-11T01:30:00Z"},
          "end": {"dateTime": "2026-03-11T02:30:00Z"}}
    antes = mapear_evento(ev, "primary", TZ, datetime(2026, 3, 11, 2, 0, tzinfo=timezone.utc))
    assert antes["origem"] == "google_calendar"
    assert antes["tipo"] == "evento"
    assert antes["data"] == date(2026, 3, 10)
    assert antes["inicio"] == datetime(2026, 3, 11, 1, 30, tzinfo=timezone.utc)
    assert antes["inicio"].tzinfo is not None and antes["fim"].tzinfo is not None
    assert antes["status"] == "pendente"
    depois = mapear_evento(ev, "primary", TZ, datetime(2026, 3, 11, 3, 0, tzinfo=timezone.utc))
    assert depois["status"] == "concluida"


def _test_evento_dia_inteiro():
    ev = {"id": "rec_20260310", "recurringEventId": "rec", "status": "confirmed", "summary": "Feriado",
          "start": {"date": "2026-03-10"}, "end": {"date": "2026-03-11"}}
    linha = mapear_evento(ev, "primary", TZ, datetime(2026, 3, 1, tzinfo=timezone.utc))
    assert linha["data"] == date(2026, 3, 10)
    assert linha["inicio"] is None and linha["fim"] is None
    assert linha["id_externo"] == "rec_20260310"
    assert linha["status"] == "pendente"
    assert mapear_evento(ev, "primary", TZ, datetime(2026, 3, 12, tzinfo=timezone.utc))["status"] == "concluida"


def _test_normalizar_titulo():
    assert normalizar_titulo(" Ler ") == normalizar_titulo("ler")


def _test_sem_import_google_no_modulo():
    fonte = Path(google_tasks_service.__file__).read_text(encoding="utf-8")
    for linha in fonte.splitlines():
        if not linha.startswith((" ", "\t")):
            assert "googleapiclient" not in linha and "google." not in linha
