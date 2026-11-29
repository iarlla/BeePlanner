"""Componente visual da Roda da Vida: teia, eixos e polígono de progresso."""

import math

import flet as ft
import flet.canvas as cv

MIN_EIXOS = 3
MAX_EIXOS = 12


def _ponto(i: int, n: int, raio: float, cx: float, cy: float) -> tuple[float, float]:
    angulo = (i * 2 * math.pi / n) - (math.pi / 2)
    return cx + raio * math.cos(angulo), cy + raio * math.sin(angulo)


def _poligono(pontos: list[tuple[float, float]], paint: ft.Paint) -> cv.Path:
    elementos: list = [cv.Path.MoveTo(*pontos[0])]
    elementos += [cv.Path.LineTo(x, y) for x, y in pontos[1:]]
    elementos.append(cv.Path.Close())
    return cv.Path(elements=elementos, paint=paint)


def desenhar_roda_dinamica(
    quantidade_eixos: int,
    raio: float = 100,
    centro_x: float = 150,
    centro_y: float = 150,
    valores: list[float] | None = None,
) -> list:
    """Monta as shapes da roda: um eixo por área, a teia e, se houver valores, o progresso."""
    if not MIN_EIXOS <= quantidade_eixos <= MAX_EIXOS:
        raise ValueError(
            f"A roda precisa de {MIN_EIXOS} a {MAX_EIXOS} eixos (recebeu {quantidade_eixos})."
        )
    if valores is not None and len(valores) != quantidade_eixos:
        raise ValueError(
            f"Esperava {quantidade_eixos} valores, recebeu {len(valores)}."
        )

    n = quantidade_eixos
    traco = ft.Paint(style=ft.PaintingStyle.STROKE, color=ft.Colors.BLUE_GREY_700, stroke_width=1)
    bordas = [_ponto(i, n, raio, centro_x, centro_y) for i in range(n)]

    shapes: list = [
        cv.Path(
            elements=[cv.Path.MoveTo(centro_x, centro_y), cv.Path.LineTo(x, y)],
            paint=traco,
        )
        for x, y in bordas
    ]
    shapes.append(_poligono(bordas, traco))

    if valores is not None:
        progresso = [
            _ponto(i, n, raio * min(1.0, max(0.0, float(v))), centro_x, centro_y)
            for i, v in enumerate(valores)
        ]
        shapes.append(
            _poligono(
                progresso,
                ft.Paint(style=ft.PaintingStyle.FILL, color=ft.Colors.with_opacity(0.4, ft.Colors.AMBER)),
            )
        )

    return shapes
