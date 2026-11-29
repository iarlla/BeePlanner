"""Entrypoint Flet do BeePlanner (python -m app.main): navegação entre dashboard, metas e relato."""

from __future__ import annotations

from typing import Callable

import flet as ft

from app.config.configuracao import carregar_config
from app.controllers.dashboard_controller import DashboardController
from app.controllers.meta_controller import MetaController
from app.controllers.sync_controller import SyncController
from app.models.banco import conectar
from app.views.dashboard.dashboard_view import construir_dashboard
from app.views.janela_relato import construir_relato
from app.views.metas.metas_view import construir_metas

_TITULO = "BeePlanner"


def _seguro(construir: Callable[[], ft.Control]) -> ft.Control:
    """Constrói a view; em falha (ex.: banco fora do ar) mostra a mensagem de erro."""
    try:
        return construir()
    except Exception as erro:  # noqa: BLE001 - a página continua navegável
        return ft.Text(f"Falha ao carregar a tela: {erro}", color=ft.Colors.RED)


def main(page: ft.Page) -> None:
    """Configura a página (título, tema, mobile-first) e a navegação entre as views."""
    config = carregar_config()

    def fabrica():
        return conectar(config)

    dashboard = DashboardController(fabrica)
    metas = MetaController(fabrica)
    sync = SyncController(config, fabrica)

    views: list[Callable[[], ft.Control]] = [
        lambda: construir_dashboard(dashboard, sync),
        lambda: construir_metas(metas),
        lambda: construir_relato(config),
    ]

    page.title = _TITULO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.AMBER)
    page.padding = 12

    def mostrar(indice: int) -> None:
        page.clean()
        page.add(_seguro(views[indice]))
        page.update()

    def ao_trocar(e) -> None:
        mostrar(e.control.selected_index or 0)

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=ao_trocar,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.DASHBOARD, label="Dashboard"),
            ft.NavigationBarDestination(icon=ft.Icons.FLAG, label="Metas"),
            ft.NavigationBarDestination(icon=ft.Icons.MAIL, label="Relato"),
        ],
    )
    mostrar(0)


def executar() -> None:
    """Chama ft.app(target=main); na falta de ft.app (Flet >= 1.0) usa ft.run(main)."""
    app = getattr(ft, "app", None)
    if app is not None:
        app(target=main)
    else:
        ft.run(main)


if __name__ == "__main__":
    executar()
