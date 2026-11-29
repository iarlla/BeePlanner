"""Controller do botão de sync na UI: roda o sync do Google sem levantar exceção."""

from __future__ import annotations

from typing import Any, Callable

from app.services.google_tasks_service import obter_servicos, sincronizar


class SyncController:
    """Abre conexão pela fábrica, obtém os serviços Google e roda o sync incremental."""

    def __init__(self, config: Any, fabrica_conexao: Callable):
        self._config = config
        self._fabrica = fabrica_conexao

    def sincronizar_agora(self) -> tuple[bool, str]:
        """Devolve (True, resumo com contagens) ou (False, mensagem de erro); nunca levanta."""
        try:
            conn = self._fabrica()
        except Exception as erro:  # noqa: BLE001 - a view só recebe a mensagem
            return False, f"Falha ao conectar ao banco: {erro}"
        try:
            servicos = obter_servicos(self._config)
            contagens = sincronizar(conn, servicos, self._config)
        except Exception as erro:  # noqa: BLE001
            return False, f"Falha na sincronização: {erro}"
        finally:
            try:
                conn.close()
            except Exception:  # noqa: BLE001
                pass
        partes = ", ".join(f"{chave}: {valor}" for chave, valor in contagens.items())
        return True, f"Sincronizado ({partes})"
