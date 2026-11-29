"""Leitura do .env para os relatos: banco, SMTP, destinatários, fuso do relato,
agendas Google e caminho do token OAuth (fora do git)."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo

_RAIZ = Path(__file__).resolve().parents[3]
_TOKEN_PADRAO = Path.home() / ".config" / "beeplanner" / "google_token.json"


@dataclass(frozen=True)
class Config:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    email_address: str
    email_app_password: str
    destinatarios: list[str] = field(default_factory=list)
    tz_relato: ZoneInfo = field(default_factory=lambda: ZoneInfo("America/Sao_Paulo"))
    google_calendarios: list[str] = field(default_factory=lambda: ["primary"])
    google_token_path: Path = _TOKEN_PADRAO


def _lista(valor: str | None) -> list[str]:
    return [p.strip() for p in (valor or "").split(",") if p.strip()]


def _ambiente() -> dict[str, str]:
    valores: dict[str, str] = {}
    try:
        from dotenv import dotenv_values

        valores.update({k: v for k, v in dotenv_values(_RAIZ / ".env").items() if v is not None})
    except ImportError:
        pass
    valores.update(os.environ)
    return valores


def carregar_config(env: Mapping[str, str] | None = None) -> Config:
    """Monta o Config a partir de `env` ou, se None, do .env da raiz + os.environ."""
    e = _ambiente() if env is None else env
    destinatarios = _lista(e.get("EMAIL_DESTINATARIO")) or _lista(e.get("EMAIL_DEFAULT_DESTINATARY"))
    token = e.get("GOOGLE_TOKEN_PATH")
    return Config(
        db_host=e.get("DB_HOST", "localhost"),
        db_port=int(e.get("DB_PORT") or 5432),
        db_name=e.get("DB_NAME", ""),
        db_user=e.get("DB_USER", ""),
        db_password=e.get("DB_PASSWORD", ""),
        email_address=e.get("EMAIL_ADDRESS", ""),
        email_app_password=e.get("EMAIL_APP_PASSWORD", ""),
        destinatarios=destinatarios,
        tz_relato=ZoneInfo(e.get("TZ_RELATO") or "America/Sao_Paulo"),
        google_calendarios=_lista(e.get("GOOGLE_CALENDARIOS")) or ["primary"],
        google_token_path=Path(token).expanduser() if token else _TOKEN_PADRAO,
    )
