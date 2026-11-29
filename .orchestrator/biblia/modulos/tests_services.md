# Módulo tests/services

4 nós (implementado 4)

- `tests/services/test_envio.py` (modulo, implementado) — Testa o envio dos relatos por e-mail, o salvamento da ata e o envio com ata, com SMTP e banco falsos.
- `tests/services/test_google_api.py` (modulo, implementado) — Testa a autenticação OAuth e a criação dos serviços do Google com credenciais falsas.
- `tests/services/test_sync_google.py` (modulo, implementado) — Testa a orquestração do sync com os serviços Google e a conexão falsos.
- `tests/services/test_sync_mapeamento.py` (modulo, implementado) — Testa o mapeamento de tarefas e eventos do Google para linhas do banco, incluindo o tratamento de fuso horário e de títulos.
