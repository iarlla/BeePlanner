"""Funções de data ISO 8601 compartilhadas pelo Python do BeePlanner."""

from datetime import date, datetime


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


_DIAS_SEMANA_PT = (
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
)

_MESES_PT = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)


def formatar_data_padrao(momento: datetime) -> str:
    """Formata um momento como 'Dia 001, Semana 01, quinta-feira, 01 de janeiro de 2026, 08:30:00'.

    Função pura: nomes pt-BR vêm de tabelas locais (sem setlocale).
    """
    d = momento.date()
    _, semana = semana_iso(d)
    dia_semana = _DIAS_SEMANA_PT[dia_semana_iso(d) - 1]
    mes = _MESES_PT[d.month - 1]
    return (
        f"Dia {dia_do_ano(d):03d}, Semana {semana:02d}, {dia_semana}, "
        f"{d.day:02d} de {mes} de {d.year:04d}, "
        f"{momento.hour:02d}:{momento.minute:02d}:{momento.second:02d}"
    )
