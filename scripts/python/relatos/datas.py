"""Funções de data ISO 8601 compartilhadas pelo Python do BeePlanner."""

from datetime import date


def semana_iso(d: date) -> tuple[int, int]:
    """Devolve (ano ISO, semana ISO) via date.isocalendar()."""
    iso = d.isocalendar()
    return iso[0], iso[1]


def rotulo_semana(d: date) -> str:
    """Rótulo da semana ISO no formato AAAA-Www (ex.: 2026-W48)."""
    ano, semana = semana_iso(d)
    return f"{ano:04d}-W{semana:02d}"


def dia_semana_iso(d: date) -> int:
    """Dia da semana ISO: segunda = 1 ... domingo = 7."""
    return d.isoweekday()


def dia_do_ano(d: date) -> int:
    """Número do dia no ano civil (1 a 366)."""
    return d.timetuple().tm_yday


def semanas_no_ano(ano: int) -> int:
    """Quantidade de semanas ISO do ano (52 ou 53)."""
    return date(ano, 12, 28).isocalendar()[1]
