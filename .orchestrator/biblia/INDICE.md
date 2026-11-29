# Índice da bíblia

Nós: 112 (planejado: 37, implementado: 75, validado: 0) · módulos: 7
Detalhe completo (assinatura e intenção de cada nó) em `biblia/modulos/<módulo>.md`: ache com Grep.

## Conceitos — 33 nós (planejado 15, implementado 18) · modulos/Conceitos.md
- `contrato:api-google` — APIs Google Tasks (todas as listas, tasks.list com showCompleted/showHidden e updatedMin) e Calendar (agenda principal + extras, events.list singleEvents=true), via … (planejado)
- `contrato:cli-relatos` — python -m relatos --periodo diario|semanal|mensal|anual [--data AAAA-MM-DD] [--para email] [--simular] [--sem-sync]; python -m relatos sync. --simular gera HTML sem enviar; … (planejado)
- `contrato:email-relato-periodico` — E-mail HTML de relato diário/semanal/mensal/anual: cabeçalho com período e rótulo ISO, resumo de contagem por status, itens agrupados por dia … (planejado)
- `contrato:env-relatos` — Chaves do .env: DB_*, EMAIL_ADDRESS, EMAIL_APP_PASSWORD, EMAIL_DESTINATARIO (lista por vírgula), TZ_RELATO (padrão America/Sao_Paulo), GOOGLE_CALENDARIOS (agendas extras), caminho do token OAuth … (planejado)
- `entidade:itens-agenda` — Tabela fact_itens_agenda: tarefas e eventos do Google (origem, id_externo único por origem, tipo, titulo, data local, inicio/fim, status, concluida_em, meta_id, … (planejado)
- +28 nós
## demo/view — 2 nós (implementado 2) · modulos/demo_view.md
- `demo/view/beeplanner.js` — Módulo JS compartilhado pelas páginas index, dashboard, metas, tarefas e roda-da-vida. Centraliza funções comuns, inclusive a data do cabeçalho com … (implementado)
- `demo/view/beeplanner.js#semanaIso` — Calcula ano e semana ISO 8601 de uma data local (quinta da semana define o ano), usada no cabeçalho em … (implementado)
## scripts/daily_ops — 2 nós (implementado 2) · modulos/scripts_daily_ops.md
- `scripts/daily_ops/seed_from_csv.py` — Script de carga que lê metas_12_areas.csv e popula o PostgreSQL (dim_subcategorias/dim_metas com subcategoria_id), com conexão pelo .env. (implementado)
- `scripts/daily_ops/seed_from_csv.py#rodar_seed` — Executa a carga do CSV numa transação no Postgres: resolve a subcategoria de cada área e insere as metas em … (implementado)
## scripts/python — 18 nós (implementado 18) · modulos/scripts_python.md
- `scripts/python/Gerador_de_Calendário.py` — Módulo que gera a dimensão de calendário do ano e calcula a quantidade de dias-alvo de cada meta a partir … (implementado)
- `scripts/python/Gerador_de_Calendário.py#calculate_goal_target` — Calcula quantos dias uma meta deve ser cumprida no ano: metas diárias contam todos os dias do calendário, e metas … (implementado)
- `scripts/python/Gerador_de_Calendário.py#generate_calendar_dimension` — Gera um DataFrame com um registro por dia entre dois anos, com ano, mês, dia da semana ISO (1 = … (implementado)
- `scripts/python/agenda_email.py` — Atalho mantido por compatibilidade: abre a janela de relatos (relatos.janela.abrir_janela). Sem lógica própria de HTML, banco ou SMTP. (implementado)
- `scripts/python/agenda_email.py#acao_botao_enviar` — OBSOLETA: lógica movida para scripts/python/relatos/janela.py na F05; remover do agenda_email.py e da bíblia. (implementado)
- +13 nós
## scripts/python/relatos — 49 nós (planejado 22, implementado 27) · modulos/scripts_python_relatos.md
- `scripts/python/relatos/__main__.py` — Entrada de python -m relatos: delega para cli.main e sai com o código devolvido. (planejado)
- `scripts/python/relatos/cli.py` — Linha de comando dos relatos e do sync, para o agendador (cron / Agendador de Tarefas); nunca abre janela. (planejado)
- `scripts/python/relatos/cli.py#main` — Interpreta contrato:cli-relatos, roda o sync (salvo --sem-sync), calcula o período, consulta, monta e envia ou simula; devolve 0 ou código … (planejado)
- `scripts/python/relatos/config.py` — OBSOLETO: substituído por scripts/python/relatos/configuracao.py (config.py é ignorado pelo .gitignore). Remover da bíblia. (planejado)
- `scripts/python/relatos/config.py#carregar_config` — OBSOLETO: substituído por scripts/python/relatos/configuracao.py#carregar_config. Remover da bíblia. (planejado)
- +44 nós
## tests — 1 nó (implementado 1) · modulos/tests.md
- `tests/test_seed_from_csv.py` (implementado)
## tests/relatos — 7 nós (implementado 7) · modulos/tests_relatos.md
- `tests/relatos/test_configuracao.py` (implementado)
- `tests/relatos/test_datas.py` (implementado)
- `tests/relatos/test_google_api.py` (implementado)
- `tests/relatos/test_gravacao.py` (implementado)
- `tests/relatos/test_periodo.py` (implementado)
- +2 nós
