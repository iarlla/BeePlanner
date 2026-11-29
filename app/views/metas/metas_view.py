"""View Flet de metas (mobile-first) a partir de prototypes/: lista por eixo, edição e troca de eixos."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from app.models.meta import Meta
from app.views.components.cartao_meta import cartao_meta

if TYPE_CHECKING:
    from app.controllers.meta_controller import MetaController

_CAMPOS_META = (
    ("titulo", "Título"),
    ("subcategoria_id", "Subcategoria (id)"),
    ("eixo_id", "Eixo (id, opcional)"),
    ("frequencia_id", "Frequência (id)"),
    ("total_dias_100", "Dias para 100%"),
    ("alvo_75_percent", "Alvo 75%"),
)


def _atualizar(controle: ft.Control) -> None:
    """Atualiza só se o controle já estiver numa página (fora disso, ignora)."""
    try:
        if controle.page is not None:
            controle.update()
    except Exception:  # noqa: BLE001 - controle ainda não montado
        pass


def _meta_de_linha(linha: dict) -> Meta:
    return Meta(
        id=linha.get("id"),
        subcategoria_id=linha["subcategoria_id"],
        eixo_id=linha.get("eixo_id"),
        frequencia_id=linha["frequencia_id"],
        titulo=linha["titulo"],
        total_dias_100=linha["total_dias_100"],
        alvo_75_percent=linha["alvo_75_percent"],
    )


def _inteiro(valor: str | None) -> int | None:
    texto = (valor or "").strip()
    return int(texto) if texto else None


def construir_metas(controller: MetaController) -> ft.Control:
    """Monta a lista de metas agrupada por eixo com cartões, formulário de edição e ação de De-Para."""
    campos = {chave: ft.TextField(label=rotulo, data=chave, dense=True) for chave, rotulo in _CAMPOS_META}
    estado: dict = {"id": None}
    mensagem = ft.Text("", size=12)
    lista = ft.Column(spacing=8)
    origem = ft.TextField(label="Eixo de origem (id)", data="eixo_origem", dense=True)
    destino = ft.TextField(label="Eixo de destino (id)", data="eixo_destino", dense=True)

    def _avisar(texto: str, ok: bool) -> None:
        mensagem.value = texto
        mensagem.color = ft.Colors.GREEN_700 if ok else ft.Colors.RED_700
        _atualizar(mensagem)

    def _editar(meta: Meta) -> None:
        estado["id"] = meta.id
        for chave, _ in _CAMPOS_META:
            valor = getattr(meta, chave)
            campos[chave].value = "" if valor is None else str(valor)
            _atualizar(campos[chave])

    def _limpar() -> None:
        estado["id"] = None
        for campo in campos.values():
            campo.value = ""
            _atualizar(campo)

    def _recarregar() -> None:
        grupos: dict = {}
        for linha in controller.listar():
            grupos.setdefault(linha.get("eixo_id"), []).append(_meta_de_linha(linha))
        controles: list[ft.Control] = []
        for eixo in sorted(grupos, key=lambda e: (e is None, e or 0)):
            titulo = f"Eixo {eixo}" if eixo is not None else "Sem eixo"
            controles.append(ft.Text(titulo, size=18, weight=ft.FontWeight.BOLD))
            for meta in grupos[eixo]:
                controles.append(
                    ft.Column(
                        [
                            cartao_meta(meta),
                            ft.TextButton(
                                "Editar",
                                icon=ft.Icons.EDIT,
                                data=f"editar:{meta.id}",
                                on_click=lambda _e, m=meta: _editar(m),
                            ),
                        ],
                        spacing=2,
                    )
                )
        if not controles:
            controles.append(ft.Text("Nenhuma meta cadastrada."))
        lista.controls = controles
        _atualizar(lista)

    def _salvar(_evento) -> None:
        try:
            titulo = (campos["titulo"].value or "").strip()
            obrigatorios = {
                k: _inteiro(campos[k].value)
                for k in ("subcategoria_id", "frequencia_id", "total_dias_100", "alvo_75_percent")
            }
            if not titulo or any(v is None for v in obrigatorios.values()):
                raise ValueError("Preencha título, subcategoria, frequência, dias e alvo.")
            meta = Meta(
                id=estado["id"],
                eixo_id=_inteiro(campos["eixo_id"].value),
                titulo=titulo,
                **obrigatorios,
            )
            controller.salvar(meta)
        except ValueError as erro:
            _avisar(str(erro), False)
            return
        except Exception as erro:  # noqa: BLE001 - erro do banco vira aviso na tela
            _avisar(f"Erro ao salvar: {erro}", False)
            return
        _limpar()
        _recarregar()
        _avisar("Meta salva.", True)

    def _trocar(_evento) -> None:
        try:
            de, para = _inteiro(origem.value), _inteiro(destino.value)
            if de is None or para is None:
                raise ValueError("Informe os eixos de origem e destino.")
            movidas = controller.trocar_eixos({de: para})
        except ValueError as erro:
            _avisar(str(erro), False)
            return
        except Exception as erro:  # noqa: BLE001 - erro do banco vira aviso na tela
            _avisar(f"Erro ao trocar eixos: {erro}", False)
            return
        _recarregar()
        _avisar(f"{movidas} meta(s) movida(s).", True)

    _recarregar()

    formulario = ft.Column(
        [
            ft.Text("Criar / editar meta", size=18, weight=ft.FontWeight.BOLD),
            *campos.values(),
            ft.Row(
                [
                    ft.FilledButton("Salvar", icon=ft.Icons.SAVE, data="salvar", on_click=_salvar),
                    ft.TextButton("Nova", data="nova", on_click=lambda _e: _limpar()),
                ]
            ),
        ],
        spacing=8,
    )
    de_para = ft.Column(
        [
            ft.Text("Trocar eixos (De-Para)", size=18, weight=ft.FontWeight.BOLD),
            origem,
            destino,
            ft.OutlinedButton(
                "Trocar eixos", icon=ft.Icons.SWAP_HORIZ, data="trocar_eixos", on_click=_trocar
            ),
        ],
        spacing=8,
    )
    return ft.Column(
        [
            ft.Text("Metas", size=24, weight=ft.FontWeight.BOLD),
            mensagem,
            lista,
            formulario,
            de_para,
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        expand=True,
    )
