import flet.canvas as cv
import pytest

from app.views.components.roda_da_vida import desenhar_roda_dinamica


@pytest.mark.parametrize("n", [2, 13, 0, -1])
def test_fora_da_faixa_gera_value_error(n):
    with pytest.raises(ValueError):
        desenhar_roda_dinamica(n)


@pytest.mark.parametrize("n", [3, 6, 12])
def test_um_eixo_por_area_mais_teia(n):
    shapes = desenhar_roda_dinamica(n)
    assert len(shapes) == n + 1
    assert all(isinstance(s, cv.Path) for s in shapes)
    teia = shapes[-1]
    assert isinstance(teia.elements[0], cv.Path.MoveTo)
    assert sum(isinstance(e, cv.Path.LineTo) for e in teia.elements) == n - 1
    assert isinstance(teia.elements[-1], cv.Path.Close)


def test_primeiro_eixo_aponta_para_cima():
    shapes = desenhar_roda_dinamica(4, raio=100, centro_x=150, centro_y=150)
    fim = shapes[0].elements[1]
    assert fim.x == pytest.approx(150)
    assert fim.y == pytest.approx(50)


def test_valores_desenham_poligono_de_progresso():
    valores = [0.0, 0.5, 1.0, 0.25]
    shapes = desenhar_roda_dinamica(4, raio=100, centro_x=150, centro_y=150, valores=valores)
    assert len(shapes) == 4 + 2
    progresso = shapes[-1]
    pontos = [e for e in progresso.elements if isinstance(e, (cv.Path.MoveTo, cv.Path.LineTo))]
    assert len(pontos) == 4
    assert isinstance(progresso.elements[-1], cv.Path.Close)
    # valor 0 -> centro; valor 1 no eixo 2 (angulo pi/2) -> (150, 250)
    assert (pontos[0].x, pontos[0].y) == (pytest.approx(150), pytest.approx(150))
    assert (pontos[2].x, pontos[2].y) == (pytest.approx(150), pytest.approx(250))
    assert (pontos[1].x, pontos[1].y) == (pytest.approx(200), pytest.approx(150))


def test_valores_fora_de_0_1_sao_limitados():
    shapes = desenhar_roda_dinamica(3, valores=[2.0, -1.0, 0.5])
    pontos = [e for e in shapes[-1].elements if isinstance(e, (cv.Path.MoveTo, cv.Path.LineTo))]
    assert (pontos[0].x, pontos[0].y) == (pytest.approx(150), pytest.approx(50))
    assert (pontos[1].x, pontos[1].y) == (pytest.approx(150), pytest.approx(150))


def test_valores_com_tamanho_errado_gera_value_error():
    with pytest.raises(ValueError):
        desenhar_roda_dinamica(4, valores=[0.5, 0.5])
