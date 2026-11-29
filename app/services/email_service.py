"""Envio SMTP dos relatos e gravação da ata em diario_bordo.

A janela usa enviar_com_ata (grava a ata e faz commit antes do SMTP); o caminho
automático usa enviar_relato, que só envia e nunca toca em diario_bordo.
"""

import smtplib
from datetime import date
from email.message import EmailMessage

from app.config.configuracao import Config
from app.models.datas import dia_do_ano, semana_iso

_SMTP_HOST = "smtp.gmail.com"
_SMTP_PORTA = 465

_SQL_UPSERT_ATA = """
INSERT INTO diario_bordo (data_diario, dia_ano, semana_ano, texto_completo)
VALUES (%s, %s, %s, %s)
ON CONFLICT (data_diario) DO UPDATE SET
    dia_ano = EXCLUDED.dia_ano,
    semana_ano = EXCLUDED.semana_ano,
    texto_completo = EXCLUDED.texto_completo
"""


def enviar_email(
    config: Config, para: list[str], assunto: str, html: str, smtp_factory=smtplib.SMTP_SSL
) -> None:
    """Envia o HTML por SMTP SSL com EMAIL_ADDRESS/EMAIL_APP_PASSWORD; levanta exceção em falha."""
    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = config.email_address
    msg["To"] = ", ".join(para)
    msg.set_content("Este relato requer um leitor de e-mail com suporte a HTML.")
    msg.add_alternative(html, subtype="html")
    with smtp_factory(_SMTP_HOST, _SMTP_PORTA) as smtp:
        smtp.login(config.email_address, config.email_app_password)
        smtp.send_message(msg)


def salvar_ata(conn, dia: date, html: str) -> None:
    """Upsert da ata em diario_bordo por data_diario, com dia do ano e semana ISO."""
    _, semana = semana_iso(dia)
    with conn.cursor() as cur:
        cur.execute(_SQL_UPSERT_ATA, (dia, dia_do_ano(dia), semana, html))


def _enviar(config: Config, para: list[str], assunto: str, html: str) -> tuple[bool, str]:
    try:
        enviar_email(config, para, assunto, html, smtp_factory=smtplib.SMTP_SSL)
    except Exception as erro:  # noqa: BLE001 - o motivo volta para quem chamou
        return False, f"{type(erro).__name__}: {erro}"
    return True, "enviado"


def enviar_com_ata(
    conn, config: Config, para: list[str], assunto: str, html: str, dia: date
) -> tuple[bool, str]:
    """Grava a ata e faz commit; só depois envia. Se o envio falhar a ata fica salva."""
    salvar_ata(conn, dia, html)
    conn.commit()
    return _enviar(config, para, assunto, html)


def enviar_relato(config: Config, para: list[str], assunto: str, html: str) -> tuple[bool, str]:
    """Caminho automático: só envia, sem banco."""
    return _enviar(config, para, assunto, html)
