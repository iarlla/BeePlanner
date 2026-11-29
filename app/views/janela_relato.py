"""View Flet de envio manual dos relatos.

Permite escolher o tipo de relato e o destinatário (padrão EMAIL_DESTINATARIO),
editar o HTML pré-preenchido e enviar. No relato diário a ata é gravada em
diario_bordo antes do SMTP (enviar_com_ata); os demais só enviam (enviar_email).
Importar este módulo não abre janela: a janela só é aberta em abrir_janela.
"""

from __future__ import annotations

from datetime import date, datetime

import flet as ft

from app.config.configuracao import Config, carregar_config
from app.models.banco import conectar
from app.models.consulta import buscar_ata, buscar_itens
from app.models.periodo import periodo, referencia_padrao
from app.services.email_service import enviar_com_ata, enviar_email
from app.views.email.relato import assunto_relato, montar_relato

_TIPOS = ("diario", "semanal", "mensal", "anual")


def _hoje(config: Config) -> date:
    return datetime.now(config.tz_relato).date()


def _preparar(config: Config, tipo: str) -> tuple[str, str, date]:
    """Monta (html, assunto, dia de referência) do relato; no diário reaproveita a ata do dia, se houver."""
    referencia = referencia_padrao(tipo, _hoje(config))
    inicio, fim, rotulo = periodo(tipo, referencia)
    conn = conectar(config)
    try:
        if tipo == "diario":
            ata = buscar_ata(conn, inicio)
            html = ata or montar_relato(tipo, inicio, fim, rotulo, buscar_itens(conn, inicio, fim))
        else:
            html = montar_relato(tipo, inicio, fim, rotulo, buscar_itens(conn, inicio, fim))
    finally:
        conn.close()
    return html, assunto_relato(tipo, rotulo), inicio


def _enviar(config: Config, tipo: str, para: list[str], assunto: str, html: str, dia: date) -> tuple[bool, str]:
    """Diário: grava a ata (commit) e só então envia. Demais: só envia."""
    if tipo == "diario":
        conn = conectar(config)
        try:
            return enviar_com_ata(conn, config, para, assunto, html, dia)
        finally:
            conn.close()
    try:
        enviar_email(config, para, assunto, html)
    except Exception as erro:  # noqa: BLE001 - o motivo vai para a janela
        return False, f"{type(erro).__name__}: {erro}"
    return True, "enviado"


def _destinatarios(texto: str) -> list[str]:
    return [p.strip() for p in texto.split(",") if p.strip()]


def _atualizar(controle: ft.Control) -> None:
    """Atualiza só se o controle já estiver numa página (fora disso, ignora)."""
    try:
        if controle.page is not None:
            controle.update()
    except Exception:  # noqa: BLE001 - controle ainda não montado
        pass


def construir_relato(config: Config) -> ft.Control:
    """Monta a view de envio manual: tipo, destinatário, assunto, HTML editável e Enviar."""
    estado: dict[str, object] = {"dia": _hoje(config)}

    tipo = ft.Dropdown(
        label="Tipo de relato",
        value="diario",
        options=[ft.DropdownOption(key=t, text=t) for t in _TIPOS],
        data="tipo",
    )
    para = ft.TextField(label="Destinatário", value=", ".join(config.destinatarios), data="para")
    assunto = ft.TextField(label="Assunto", data="assunto")
    html = ft.TextField(label="Conteúdo (HTML)", multiline=True, min_lines=10, max_lines=25, data="html")
    status = ft.Text("", data="status")
    raiz: ft.Column

    def _recarregar(_e=None) -> None:
        try:
            conteudo, titulo, dia = _preparar(config, tipo.value or "diario")
        except Exception as erro:  # noqa: BLE001 - mostra o erro e segue editável
            status.value = f"Falha ao montar o relato: {erro}"
        else:
            estado["dia"] = dia
            assunto.value = titulo
            html.value = conteudo
            status.value = ""
        _atualizar(raiz)

    def _ao_enviar(_e) -> None:
        destinos = _destinatarios(para.value or "")
        titulo = (assunto.value or "").strip()
        conteudo = html.value or ""
        if not destinos or not titulo or not conteudo.strip():
            status.value = "Preencha destinatário, assunto e conteúdo."
        else:
            ok, msg = _enviar(config, tipo.value or "diario", destinos, titulo, conteudo, estado["dia"])
            status.value = f"Relato {msg}: {titulo}" if ok else f"Erro: {msg}"
        _atualizar(raiz)

    tipo.on_select = _recarregar
    enviar = ft.FilledButton("Enviar", icon=ft.Icons.SEND, data="enviar", on_click=_ao_enviar)
    raiz = ft.Column(
        [ft.Text("Relatos", size=20, weight=ft.FontWeight.BOLD), tipo, para, assunto, html, enviar, status],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    _recarregar()
    return raiz


def abrir_janela(config: Config | None = None) -> None:
    """Abre a view de relato numa janela Flet própria e bloqueia até ela ser fechada."""
    config = config or carregar_config()

    def _principal(page: ft.Page) -> None:
        page.title = "BeePlanner - Relatos"
        page.add(construir_relato(config))

    ft.run(_principal)
