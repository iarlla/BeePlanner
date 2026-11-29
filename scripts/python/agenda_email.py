"""Atalho da view Flet de envio manual do BeePlanner (abrir_janela).

Uso (a partir da raiz): python scripts/python/agenda_email.py
Toda a lógica (relato, ata em diario_bordo e SMTP) fica em app/.
"""

import sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from app.views.janela_relato import abrir_janela  # noqa: E402

if __name__ == "__main__":
    abrir_janela()
