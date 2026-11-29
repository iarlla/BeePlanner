# Índice da bíblia

Nós: 113 (planejado: 15, implementado: 98, validado: 0) · módulos: 18
Detalhe completo (assinatura e intenção de cada nó) em `biblia/modulos/<módulo>.md`: ache com Grep.

## Conceitos — 33 nós (planejado 15, implementado 18) · modulos/Conceitos.md
- `contrato:api-google` — APIs Google Tasks (todas as listas, tasks.list com showCompleted/showHidden e updatedMin) e Calendar (agenda principal + extras, events.list singleEvents=true), via … (planejado)
- `contrato:cli-relatos` — python -m app.controllers.relatos_cli --periodo diario|semanal|mensal|anual [--data AAAA-MM-DD] [--para email] [--simular] [--sem-sync]; python -m app.controllers.relatos_cli sync. Roda a partir da raiz. … (planejado)
- `contrato:email-relato-periodico` — E-mail HTML de relato diário/semanal/mensal/anual: cabeçalho com período e rótulo ISO, resumo de contagem por status, itens agrupados por dia … (planejado)
- `contrato:env-relatos` — Chaves do .env: DB_*, EMAIL_ADDRESS, EMAIL_APP_PASSWORD, EMAIL_DESTINATARIO (lista por vírgula), TZ_RELATO (padrão America/Sao_Paulo), GOOGLE_CALENDARIOS (agendas extras), caminho do token OAuth … (planejado)
- `entidade:itens-agenda` — Tabela fact_itens_agenda: tarefas e eventos do Google (origem, id_externo único por origem, tipo, titulo, data local, inicio/fim, status, concluida_em, meta_id, … (planejado)
- +28 nós
## app — 1 nó (implementado 1) · modulos/app.md
- `app/__init__.py` — Marca o pacote raiz do app dos relatos; não contém lógica. (implementado)
## app/config — 4 nós (implementado 4) · modulos/app_config.md
- `app/config/__init__.py` — Marca o pacote de configuração do app; não contém lógica. (implementado)
- `app/config/configuracao.py` — Lê o .env dos relatos (banco, SMTP, destinatários, fuso, agendas Google e caminho do token OAuth) e monta a configuração … (implementado)
- `app/config/configuracao.py#Config` — Guarda as configurações imutáveis do app: credenciais do banco e do e-mail, destinatários, fuso do relato, agendas do Google e … (implementado)
- `app/config/configuracao.py#carregar_config` — Monta a Config a partir de um mapa informado ou, se nenhum for dado, do .env da raiz somado às … (implementado)
## app/controllers — 3 nós (implementado 3) · modulos/app_controllers.md
- `app/controllers/__init__.py` — Marca o pacote de controllers; ainda sem lógica. (implementado)
- `app/controllers/relatos_cli.py` — Linha de comando dos relatos e do sync (python -m app.controllers.relatos_cli), para o agendador (cron / Agendador de Tarefas); nunca … (implementado)
- `app/controllers/relatos_cli.py#main` — Interpreta contrato:cli-relatos, roda o sync (salvo --sem-sync), calcula o período, consulta, monta e envia ou simula; devolve 0 ou código … (implementado)
## app/models — 21 nós (implementado 21) · modulos/app_models.md
- `app/models/__init__.py` — Marca o pacote de models do app; não contém lógica. (implementado)
- `app/models/banco.py` — Concentra a conexão PostgreSQL usada pelos relatos, com psycopg2 importado só na hora de conectar. (implementado)
- `app/models/banco.py#conectar` — Abre a conexão com o PostgreSQL usando as credenciais DB_* da Config, para ser reaproveitada nas leituras e gravações. (implementado)
- `app/models/consulta.py` — Lê do PostgreSQL os itens do período e a ata do dia, devolvendo dados simples que alimentam o modelo HTML … (implementado)
- `app/models/consulta.py#Item` — Representa um item de tarefa ou evento do período (tipo, título, data, início, fim, status e origem) sem depender do … (implementado)
- +16 nós
## app/services — 13 nós (implementado 13) · modulos/app_services.md
- `app/services/__init__.py` — Marca o pacote de serviços do app; não contém lógica. (implementado)
- `app/services/envio.py` — Envia os relatos por SMTP e grava a ata em diario_bordo; o caminho automático só envia e nunca altera o … (implementado)
- `app/services/envio.py#enviar_com_ata` — Grava a ata do dia e faz commit antes de enviar o e-mail, para que a ata fique salva mesmo … (implementado)
- `app/services/envio.py#enviar_email` — Monta o e-mail com HTML e versão texto e o envia por SMTP SSL com a conta configurada; levanta exceção … (implementado)
- `app/services/envio.py#enviar_relato` — Envia o relato por e-mail sem tocar no banco, usado pelo caminho automático. (implementado)
- +8 nós
## app/views — 3 nós (implementado 3) · modulos/app_views.md
- `app/views/__init__.py` — Marca o pacote de views do app; não contém lógica. (implementado)
- `app/views/janela_relato.py` — Janela Tkinter de envio manual: escolha do tipo de relato e do destinatário, edição do HTML e envio com ata. (implementado)
- `app/views/janela_relato.py#abrir_janela` — Abre a janela com tipo de relato e destinatário (padrão EMAIL_DESTINATARIO), pré-preenche o HTML do relato e envia via enviar_com_ata … (implementado)
## app/views/components — 3 nós (implementado 3) · modulos/app_views_components.md
- `app/views/components/__init__.py` — Marca o pacote de componentes visuais das views; não contém lógica. (implementado)
- `app/views/components/roda_da_vida.py` — Monta o componente visual da Roda da Vida em Flet, desenhando a teia e os eixos das áreas de vida … (implementado)
- `app/views/components/roda_da_vida.py#desenhar_roda_dinamica` — Desenha a roda da vida com a quantidade de eixos informada (mínimo de 3), incluindo a teia de fundo, para … (implementado)
## app/views/email — 7 nós (implementado 7) · modulos/app_views_email.md
- `app/views/email/__init__.py` — Marca o pacote de templates de e-mail das views; não contém lógica. (implementado)
- `app/views/email/relato.py` — Monta o HTML dos quatro tipos de relato (diário, semanal, mensal e anual) no estilo do e-mail atual, com funções … (implementado)
- `app/views/email/relato.py#agrupar_itens` — Agrupa os itens do relato por dia (diário e semanal) ou por semana ISO (mensal e anual), em ordem cronológica, … (implementado)
- `app/views/email/relato.py#assunto_relato` — Gera o assunto do e-mail do relato com o tipo e o rótulo do período, como 'BeePlanner · Relato semanal … (implementado)
- `app/views/email/relato.py#blocos_rotina` — Gera o HTML dos blocos de rotina por período (manhã, tarde e noite) do e-mail diário, com o espaço reservado … (implementado)
- +2 nós
## prototypes/view — 1 nó (implementado 1) · modulos/prototypes_view.md
- `prototypes/view/beeplanner.js` — JS compartilhado pelas páginas do protótipo (índice, dashboard, metas, tarefas e roda da vida), incluindo a data do cabeçalho em … (implementado)
## scripts/daily_ops — 2 nós (implementado 2) · modulos/scripts_daily_ops.md
- `scripts/daily_ops/seed_from_csv.py` — Script de carga que lê metas_12_areas.csv e popula o banco SQLite local do MVP com a configuração mestre da roda … (implementado)
- `scripts/daily_ops/seed_from_csv.py#rodar_seed` — Executa a carga do CSV dentro de uma transação, criando primeiro a configuração 'Teia de Aranha (12 Eixos)' com 3 … (implementado)
## scripts/python — 10 nós (implementado 10) · modulos/scripts_python.md
- `scripts/python/Gerador_de_Calendário.py` — Módulo que gera a dimensão de calendário do ano e calcula a quantidade de dias-alvo de cada meta a partir … (implementado)
- `scripts/python/Gerador_de_Calendário.py#calculate_goal_target` — Calcula quantos dias uma meta deve ser cumprida no ano: metas diárias contam todos os dias do calendário, e metas … (implementado)
- `scripts/python/Gerador_de_Calendário.py#generate_calendar_dimension` — Gera um DataFrame com um registro por dia entre dois anos, com ano, mês, dia da semana (0 = segunda) … (implementado)
- `scripts/python/agenda_email.py` — Aplicativo Tkinter que monta a agenda diária do BeePlanner em HTML, envia por e-mail via SMTP e grava o diário … (implementado)
- `scripts/python/calc_metas_2026.py` — Script que calcula a quantidade de dias-alvo de 2026 para cada meta, lendo o CSV de metas do Notion e … (implementado)
- +5 nós
## tests/config — 1 nó (implementado 1) · modulos/tests_config.md
- `tests/config/test_configuracao.py` — Testa a leitura da configuração do app, como a separação de destinatários por vírgula e o fallback da variável de … (implementado)
## tests/controllers — 1 nó (implementado 1) · modulos/tests_controllers.md
- `tests/controllers/test_relatos_cli.py` (implementado)
## tests/models — 4 nós (implementado 4) · modulos/tests_models.md
- `tests/models/test_consulta.py` — Testa as consultas de itens e da ata com cursor falso, sem banco real. (implementado)
- `tests/models/test_datas.py` — Testa as funções de data ISO, como a virada de ano e o rótulo da semana 53. (implementado)
- `tests/models/test_gravacao.py` — Testa a gravação de itens, check-ins e marcadores, e a leitura de marcadores, com cursor falso. (implementado)
- `tests/models/test_periodo.py` — Testa o cálculo dos períodos dos relatos e a data de referência, incluindo a virada de ano nas semanas ISO. (implementado)
## tests/scripts — 1 nó (implementado 1) · modulos/tests_scripts.md
- `tests/scripts/test_seed_from_csv.py` — Testa o script de carga inicial a partir de CSV com cursor falso, carregando o módulo pelo caminho do arquivo. (implementado)
## tests/services — 4 nós (implementado 4) · modulos/tests_services.md
- `tests/services/test_envio.py` — Testa o envio dos relatos por e-mail, o salvamento da ata e o envio com ata, com SMTP e banco … (implementado)
- `tests/services/test_google_api.py` — Testa a autenticação OAuth e a criação dos serviços do Google com credenciais falsas. (implementado)
- `tests/services/test_sync_google.py` — Testa a orquestração do sync com os serviços Google e a conexão falsos. (implementado)
- `tests/services/test_sync_mapeamento.py` — Testa o mapeamento de tarefas e eventos do Google para linhas do banco, incluindo o tratamento de fuso horário e … (implementado)
## tests/views — 1 nó (implementado 1) · modulos/tests_views.md
- `tests/views/test_email_relato.py` — Testa a montagem do HTML dos relatos, o agrupamento de itens, o assunto, os blocos de rotina e o resumo … (implementado)
