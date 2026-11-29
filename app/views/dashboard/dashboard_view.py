"""View Flet do dashboard (mobile-first) a partir de prototypes/: roda da vida, totais e botão de sync."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import flet as ft
import flet.canvas as cv

from app.views.components.roda_da_vida import MAX_EIXOS, MIN_EIXOS, desenhar_roda_dinamica

if TYPE_CHECKING:
    from app.controllers.dashboard_controller import DashboardController
    from app.controllers.sync_controller import SyncController

_TAMANHO_RODA = 300
_ALVO_GLOBAL = "Alvo: 75% da Colmeia"


def _pct(valor: float) -> str:
    return f"{round(valor * 100)}%"


def _cartao(conteudo: ft.Control) -> ft.Container:
    return ft.Container(
        content=conteudo,
        padding=16,
        border_radius=12,
        bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.AMBER),
    )


def _cartao_totais(resumo: dict) -> ft.Container:
    return _cartao(
        ft.Column(
            [
                ft.Text("Média de Rumo", weight=ft.FontWeight.BOLD),
                ft.Text(_ALVO_GLOBAL, size=12),
                ft.Text(_pct(resumo["percentual"]), size=32, weight=ft.FontWeight.BOLD),
                ft.Text(f"Check-ins no ano: {resumo['total_checkins']} / {resumo['total_alvo']}"),
            ],
            spacing=4,
        )
    )


def _roda(resumo: dict) -> ft.Control:
    eixos = resumo["eixos"]
    if not resumo.get("roda_valida") or not MIN_EIXOS <= len(eixos) <= MAX_EIXOS:
        return ft.Text(
            f"Cadastre metas em {MIN_EIXOS} a {MAX_EIXOS} eixos para ver a Roda da Vida "
            f"(há {len(eixos)})."
        )
    meio = _TAMANHO_RODA / 2
    shapes = desenhar_roda_dinamica(
        len(eixos),
        raio=meio - 20,
        centro_x=meio,
        centro_y=meio,
        valores=[e["percentual"] for e in eixos],
    )
    return ft.Container(
        content=cv.Canvas(shapes=shapes, width=_TAMANHO_RODA, height=_TAMANHO_RODA),
        width=_TAMANHO_RODA,
        height=_TAMANHO_RODA,
        alignment=ft.Alignment(0, 0),
    )


def _cartao_eixo(eixo: dict) -> ft.Container:
    return _cartao(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(f"Eixo {eixo['eixo_id']}", weight=ft.FontWeight.BOLD),
                        ft.Text(f"{_pct(eixo['percentual'])} / 75%"),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.ProgressBar(value=eixo["percentual"], color=ft.Colors.AMBER),
                ft.Text(f"{eixo['checkins']} de {eixo['alvo']} check-ins", size=12),
            ],
            spacing=6,
        )
    )


def _atualizar(controle: ft.Control) -> None:
    """Atualiza só se o controle já estiver numa página (fora disso, ignora)."""
    try:
        if controle.page is not None:
            controle.update()
    except Exception:  # noqa: BLE001 - controle ainda não montado
        pass


def _area_sync(sync: SyncController) -> ft.Control:
    mensagem = ft.Text("", size=12)

    def _ao_clicar(_evento) -> None:
        _ok, texto = sync.sincronizar_agora()
        mensagem.value = texto
        mensagem.color = ft.Colors.GREEN_700 if _ok else ft.Colors.RED_700
        _atualizar(mensagem)

    botao = ft.FilledButton("Sincronizar agora", icon=ft.Icons.SYNC, on_click=_ao_clicar, data="sync")
    return ft.Column([botao, mensagem], spacing=4)


def construir_dashboard(
    controller: DashboardController, sync: SyncController | None = None
) -> ft.Control:
    """Monta a coluna do dashboard com a roda (desenhar_roda_dinamica) e cartões por eixo."""
    resumo = controller.resumo(date.today().year)
    controles: list[ft.Control] = [
        ft.Text("BeePlanner", size=24, weight=ft.FontWeight.BOLD),
        ft.Text("\"O que não é medido não é gerenciado.\"", italic=True, size=12),
    ]
    if sync is not None:
        controles.append(_area_sync(sync))
    controles += [
        _cartao_totais(resumo),
        ft.Text("Roda da Vida (Balanceamento)", size=18, weight=ft.FontWeight.BOLD),
        _roda(resumo),
        ft.Text("Progresso por eixo", size=18, weight=ft.FontWeight.BOLD),
        *[_cartao_eixo(e) for e in resumo["eixos"]],
    ]
    return ft.Column(
        controles,
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        expand=True,
    )
