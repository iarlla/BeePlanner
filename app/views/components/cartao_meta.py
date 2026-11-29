"""Componente Flet reutilizável de cartão de meta."""

from __future__ import annotations

import flet as ft

from app.models.meta import Meta


def cartao_meta(meta: Meta, progresso: float | None = None) -> ft.Control:
    """Cartão com título, frequência e barra de progresso (0 a 1) da meta."""
    valor = min(1.0, max(0.0, float(progresso or 0.0)))
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(meta.titulo, weight=ft.FontWeight.BOLD),
                ft.Text(
                    f"Frequência {meta.frequencia_id} · alvo {meta.alvo_75_percent} "
                    f"de {meta.total_dias_100} dias",
                    size=12,
                ),
                ft.ProgressBar(value=valor, color=ft.Colors.AMBER),
                ft.Text(f"{round(valor * 100)}%", size=12),
            ],
            spacing=6,
        ),
        padding=16,
        border_radius=12,
        bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.AMBER),
        data="cartao_meta",
    )
