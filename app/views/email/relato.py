"""Montagem do HTML dos quatro tipos de relato, mantendo o estilo do e-mail atual; funções puras."""

from __future__ import annotations

import html
from datetime import date

from app.models.consulta import Item
from app.models.datas import rotulo_semana

_STATUS = ("pendente", "concluida", "cancelada")
_TIPOS_POR_DIA = ("diario", "semanal")
_NOMES = {"diario": "diário", "semanal": "semanal", "mensal": "mensal", "anual": "anual"}

_IMG = '<img src="https://i.imgur.com/3H8V5jD.png" width="40px" />'
_ESTILO_CORPO = "font-family: Arial, sans-serif; color: #333; max-width: 640px;"
_ESTILO_ASIDE = ("display: block; background: #fff8e1; border-left: 4px solid #f5b400; "
                 "padding: 8px 12px; margin: 12px 0; border-radius: 4px;")
_ESTILO_H3 = "margin: 4px 0; color: #5d4300;"
_CORES = {"pendente": "#b26a00", "concluida": "#2e7d32", "cancelada": "#9e9e9e"}

_ROTINA = (
    ("MANHÃ - 6h às 11:59", ["Acordar:", "Café da manhã:", "Atividade física 1:", "Pré trabalho:"]),
    ("TARDE - 12h às 17:59", ["Estágio - registro de atividades:"]),
    ("NOITE - 18h às 23:59", ["Resumo da Aula:", "Status do TCC:"]),
)


def _validar(tipo: str) -> None:
    if tipo not in _NOMES:
        raise ValueError(f"tipo de relato inválido: {tipo!r}")


def resumo_status(itens: list[Item]) -> dict[str, int]:
    """Conta itens por status (pendente, concluida, cancelada), sempre com as três chaves."""
    contagem = {s: 0 for s in _STATUS}
    for item in itens:
        if item.status in contagem:
            contagem[item.status] += 1
    return contagem


def agrupar_itens(tipo: str, itens: list[Item]) -> list[tuple[str, list[Item]]]:
    """Agrupa por dia (diário/semanal) ou por semana ISO (mensal/anual), em ordem cronológica."""
    _validar(tipo)
    por_dia = tipo in _TIPOS_POR_DIA
    grupos: dict[str, list[Item]] = {}
    for item in sorted(itens, key=lambda i: i.data):
        rotulo = item.data.isoformat() if por_dia else rotulo_semana(item.data)
        grupos.setdefault(rotulo, []).append(item)
    return sorted(grupos.items(), key=lambda par: par[0])


def _aside(conteudo: str) -> str:
    return f'<aside style="{_ESTILO_ASIDE}">\n    {_IMG}\n{conteudo}\n</aside>'


def blocos_rotina() -> str:
    """HTML dos blocos de rotina por período do e-mail diário atual (manhã, tarde, noite) e espaço da ata."""
    partes = []
    for titulo, linhas in _ROTINA:
        lis = "\n".join(f"        <li><strong>{html.escape(l)}</strong></li>" for l in linhas)
        partes.append(_aside(f'    <h3 style="{_ESTILO_H3}">{html.escape(titulo)}</h3>\n    <ul>\n{lis}\n    </ul>'))
    return "\n".join(partes)


def _bloco_resumo(resumo: dict[str, int]) -> str:
    lis = "\n".join(
        f'        <li><strong style="color: {_CORES[s]};">{s}:</strong> {resumo[s]}</li>' for s in _STATUS
    )
    return _aside(f'    <h3 style="{_ESTILO_H3}">Resumo</h3>\n    <ul>\n{lis}\n    </ul>')


def _linha_item(item: Item) -> str:
    cor = _CORES.get(item.status, "#333")
    return (f'        <li>{html.escape(item.titulo)} <span style="color: #777;">({html.escape(item.tipo)})</span> '
            f'— <strong style="color: {cor};">{html.escape(item.status)}</strong></li>')


def _bloco_itens(tipo: str, itens: list[Item]) -> str:
    grupos = agrupar_itens(tipo, itens)
    if not grupos:
        return _aside(f'    <h3 style="{_ESTILO_H3}">Itens</h3>\n    <p>Nenhum item no período.</p>')
    partes = []
    for rotulo, grupo in grupos:
        lis = "\n".join(_linha_item(i) for i in grupo)
        partes.append(_aside(f'    <h3 style="{_ESTILO_H3}">{html.escape(rotulo)}</h3>\n    <ul>\n{lis}\n    </ul>'))
    return "\n".join(partes)


def montar_relato(tipo: str, inicio: date, fim: date, rotulo: str, itens: list[Item],
                  ata_html: str | None = None) -> str:
    """Gera o HTML completo: cabeçalho com período e rótulo, resumo por status, itens agrupados com status;
    no diário inclui rotina e ata (leitura)."""
    _validar(tipo)
    if inicio == fim:
        periodo = inicio.isoformat()
    else:
        periodo = f"{inicio.isoformat()} a {fim.isoformat()}"
    partes = [
        f'<div style="{_ESTILO_CORPO}">',
        f'<h2 style="color: #5d4300;">Relato {_NOMES[tipo]} {html.escape(rotulo)}</h2>',
        f'<p style="color: #777;">Período: {periodo}</p>',
        _bloco_resumo(resumo_status(itens)),
        _bloco_itens(tipo, itens),
    ]
    if tipo == "diario":
        partes.append(blocos_rotina())
        if ata_html:
            partes.append(_aside(f'    <h3 style="{_ESTILO_H3}">Ata do dia</h3>\n{ata_html}'))
    partes.append("<p>Com carinho, sua tão perdida Eu ❤️</p>")
    partes.append("</div>")
    return "\n".join(partes)


def assunto_relato(tipo: str, rotulo: str) -> str:
    """Assunto do e-mail do relato, ex.: 'BeePlanner · Relato semanal 2026-W48'."""
    _validar(tipo)
    return f"BeePlanner · Relato {_NOMES[tipo]} {rotulo}"
