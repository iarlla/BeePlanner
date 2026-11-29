from datetime import date
from pathlib import Path

from app.models import datas


def _test_semana_iso_virada_de_ano():
    assert datas.semana_iso(date(2025, 12, 29)) == (2026, 1)


def _test_rotulo_semana_53():
    assert datas.rotulo_semana(date(2027, 1, 1)) == "2026-W53"
    assert datas.rotulo_semana(date(2026, 11, 23)) == "2026-W48"


def _test_semanas_no_ano():
    assert datas.semanas_no_ano(2026) == 53
    assert datas.semanas_no_ano(2025) == 52


def _test_dia_semana_iso():
    assert datas.dia_semana_iso(date(2026, 11, 23)) == 1
    assert datas.dia_semana_iso(date(2026, 11, 29)) == 7


def _test_dia_do_ano():
    assert datas.dia_do_ano(date(2024, 12, 31)) == 366
    assert datas.dia_do_ano(date(2025, 1, 1)) == 1


def _test_sem_strftime_u_v():
    fonte = Path(datas.__file__).read_text(encoding="utf-8")
    assert "%U" not in fonte and "%V" not in fonte
