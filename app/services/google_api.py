"""Autenticação OAuth de app instalado e criação dos clientes Google Tasks/Calendar.

As bibliotecas google.* e googleapiclient são importadas só dentro de
obter_servicos, para que importar este módulo não exija as libs instaladas.
O token fica em config.google_token_path (fora do git); o client secret do app
instalado é lido de GOOGLE_CLIENT_SECRETS ou, se ausente, de
`client_secret.json` no mesmo diretório do token.
"""

import os
from pathlib import Path
from typing import Any

from app.config.configuracao import Config

_ESCOPOS = [
    "https://www.googleapis.com/auth/tasks.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
]


def _caminho_client_secrets(config: Config) -> Path:
    env = os.environ.get("GOOGLE_CLIENT_SECRETS")
    if env:
        return Path(env).expanduser()
    return Path(config.google_token_path).parent / "client_secret.json"


def obter_servicos(config: Config) -> tuple[Any, Any]:
    """Carrega/renova o token (abre o navegador só na 1a vez) e devolve (tasks v1, calendar v3)."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token = Path(config.google_token_path)
    creds = None
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token), _ESCOPOS)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            fluxo = InstalledAppFlow.from_client_secrets_file(
                str(_caminho_client_secrets(config)), _ESCOPOS
            )
            creds = fluxo.run_local_server(port=0)
        token.parent.mkdir(parents=True, exist_ok=True)
        token.write_text(creds.to_json())

    tasks = build("tasks", "v1", credentials=creds, cache_discovery=False)
    calendar = build("calendar", "v3", credentials=creds, cache_discovery=False)
    return tasks, calendar
