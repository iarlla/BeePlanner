"""Cálculo dos períodos dos relatos (diário, semanal ISO, mensal, anual)
e da referência padrão do agendamento."""

import calendar
from datetime import date, timedelta

from app.models.datas import dia_semana_iso, rotulo_semana

_TIPOS = ("diario", "semanal", "mensal", "anual")


def _validar(tipo: str) -> None:
    if tipo not in _TIPOS:
        raise ValueError(f"tipo de relato inválido: {tipo!r}")


def periodo(tipo: str, referencia: date) -> tuple[date, date, str]:
    """Início, fim (inclusivos) e rótulo do período que contém a referência."""
    _validar(tipo)
    if tipo == "diario":
        return referencia, referencia, referencia.isoformat()
    if tipo == "semanal":
        inicio = referencia - timedelta(days=dia_semana_iso(referencia) - 1)
        return inicio, inicio + timedelta(days=6), rotulo_semana(referencia)
    if tipo == "mensal":
        ultimo = calendar.monthrange(referencia.year, referencia.month)[1]
        return (
            referencia.replace(day=1),
            referencia.replace(day=ultimo),
            f"{referencia.year:04d}-{referencia.month:02d}",
        )
    return (
        date(referencia.year, 1, 1),
        date(referencia.year, 12, 31),
        f"{referencia.year:04d}",
    )


def referencia_padrao(tipo: str, hoje: date) -> date:
    """Hoje para diário/semanal; ontem para mensal/anual."""
    _validar(tipo)
    if tipo in ("mensal", "anual"):
        return hoje - timedelta(days=1)
    return hoje
