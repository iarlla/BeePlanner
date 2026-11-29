# Índice da bíblia

Nós: 302 (planejado: 27, implementado: 275, validado: 0) · módulos: 23
Detalhe completo (assinatura e intenção de cada nó) em `biblia/modulos/<módulo>.md`: ache com Grep.

## Conceitos — 41 nós (planejado 22, implementado 19) · modulos/Conceitos.md
- `contrato:api-google` — APIs Google Tasks (todas as listas, tasks.list com showCompleted/showHidden e updatedMin) e Calendar (agenda principal + extras, events.list singleEvents=true), via … (planejado)
- `contrato:cli-metas` — python -m app.controllers.metas_cli calcular --metas <csv notion> --calendario <csv> [--ano 2026] --saida <csv>; python -m app.controllers.metas_cli importar --csv <arquivo>. Roda … (planejado)
- `contrato:cli-relatos` — python -m app.controllers.relatos_cli --periodo diario|semanal|mensal|anual [--data AAAA-MM-DD] [--para email] [--simular] [--sem-sync]; python -m app.controllers.relatos_cli sync. Roda a partir da raiz. … (planejado)
- `contrato:email-relato-periodico` — E-mail HTML de relato diário/semanal/mensal/anual: cabeçalho com período e rótulo ISO, resumo de contagem por status, itens agrupados por dia … (planejado)
- `contrato:env-relatos` — Chaves do .env: DB_*, EMAIL_ADDRESS, EMAIL_APP_PASSWORD, EMAIL_DESTINATARIO (lista por vírgula), TZ_RELATO (padrão America/Sao_Paulo), GOOGLE_CALENDARIOS (agendas extras), caminho do token OAuth … (planejado)
- +36 nós
## app — 4 nós (implementado 4) · modulos/app.md
- `app/__init__.py` — Marca o pacote raiz do app dos relatos; não contém lógica. (implementado)
- `app/main.py` — Entrypoint Flet do BeePlanner (python -m app.main): navegação entre dashboard, metas e relato. (implementado)
- `app/main.py#executar` — Chama ft.app(target=main); usado sob __main__. (implementado)
- `app/main.py#main` — Configura a página (título, tema, mobile-first) e a navegação entre dashboard, metas e relato, criando os controllers. (implementado)
## app/config — 4 nós (implementado 4) · modulos/app_config.md
- `app/config/__init__.py` — Marca o pacote de configuração do app; não contém lógica. (implementado)
- `app/config/configuracao.py` — Lê o .env dos relatos (banco, SMTP, destinatários, fuso, agendas Google e caminho do token OAuth) e monta a configuração … (implementado)
- `app/config/configuracao.py#Config` — Guarda as configurações imutáveis do app: credenciais do banco e do e-mail, destinatários, fuso do relato, agendas do Google e … (implementado)
- `app/config/configuracao.py#carregar_config` — Monta a Config a partir de um mapa informado ou, se nenhum for dado, do .env da raiz somado às … (implementado)
## app/controllers — 15 nós (planejado 4, implementado 11) · modulos/app_controllers.md
- `app/controllers/metas_cli.py` — Linha de comando das metas (python -m app.controllers.metas_cli): calcula os dias-alvo a partir dos CSVs e importa o CSV de … (planejado)
- `app/controllers/metas_cli.py#calcular_metas` — Lê os CSVs de metas e de calendário, delega a calcular_dias_alvo e grava o resultado em caminho_saida (sem nome fixo); … (planejado)
- `app/controllers/metas_cli.py#importar_csv` — Lê o CSV com ler_csv_metas e grava com importar_metas (transação com rollback e relança); sem conn, abre via carregar_config + … (planejado)
- `app/controllers/metas_cli.py#main` — Interpreta contrato:cli-metas (subcomandos calcular e importar com argparse), chama calcular_metas ou importar_csv e devolve 0, ou != 0 com mensagem … (planejado)
- `app/controllers/__init__.py` — Marca o pacote de controllers; ainda sem lógica. (implementado)
- +10 nós
## app/models — 41 nós (planejado 1, implementado 40) · modulos/app_models.md
- `app/models/datas.py#formatar_data_padrao` — Função pura que formata um momento como 'Dia 001, Semana 01, quinta-feira, 01 de janeiro de 2026, 08:30:00', com nomes … (planejado)
- `app/models/__init__.py` — Marca o pacote de models do app; não contém lógica. (implementado)
- `app/models/banco.py` — Concentra a conexão PostgreSQL usada pelos relatos, com psycopg2 importado só na hora de conectar. (implementado)
- `app/models/banco.py#conectar` — Abre a conexão com o PostgreSQL usando as credenciais DB_* da Config, para ser reaproveitada nas leituras e gravações. (implementado)
- `app/models/calendario.py` — Model do dia de calendário e leitura de dim_calendario. (implementado)
- +36 nós
## app/services — 17 nós (implementado 17) · modulos/app_services.md
- `app/services/__init__.py` — Marca o pacote de serviços do app; não contém lógica. (implementado)
- `app/services/calculo_logistico_service.py` — Cálculo dos dias-alvo das metas migrado de scripts/python/calc_metas_2026.py, como função pura sobre DataFrames. (implementado)
- `app/services/calculo_logistico_service.py#calcular_dias_alvo` — Devolve cópia de df_metas com total_dias_100 e alvo_75_percent, mesmo resultado de calculate_targets (caracterizado antes); não grava arquivo. (implementado)
- `app/services/email_service.py` — Substitui app/services/envio.py (rename): envio SMTP dos relatos e gravação da ata em diario_bordo; o caminho automático nunca grava ata. (implementado)
- `app/services/email_service.py#enviar_com_ata` — Grava a ata e faz commit antes do SMTP. (implementado)
- +12 nós
## app/views — 4 nós (implementado 4) · modulos/app_views.md
- `app/views/__init__.py` — Marca o pacote de views do app; não contém lógica. (implementado)
- `app/views/janela_relato.py` — View Flet de envio manual dos relatos (substitui a janela Tkinter na F10): tipo, destinatário, HTML e envio com ata … (implementado)
- `app/views/janela_relato.py#abrir_janela` — Abre a view de relato numa janela Flet própria (ft.app com construir_relato); sem Tkinter. (implementado)
- `app/views/janela_relato.py#construir_relato` — View Flet de envio manual: tipo, destinatário, HTML editável e envio (diário com enviar_com_ata). (implementado)
## app/views/components — 5 nós (implementado 5) · modulos/app_views_components.md
- `app/views/components/__init__.py` — Marca o pacote de componentes visuais das views; não contém lógica. (implementado)
- `app/views/components/cartao_meta.py` — Componente Flet reutilizável de cartão de meta. (implementado)
- `app/views/components/cartao_meta.py#cartao_meta` — Cartão com título, frequência e barra de progresso (0 a 1) da meta. (implementado)
- `app/views/components/roda_da_vida.py` — Monta o componente visual da Roda da Vida em Flet, desenhando a teia e os eixos das áreas de vida … (implementado)
- `app/views/components/roda_da_vida.py#desenhar_roda_dinamica` — Desenha a teia com 3 a 12 eixos (ValueError fora da faixa, RN1) e, se houver valores 0..1, o polígono … (implementado)
## app/views/dashboard — 3 nós (implementado 3) · modulos/app_views_dashboard.md
- `app/views/dashboard/__init__.py` — Pacote da view de dashboard em Flet. (implementado)
- `app/views/dashboard/dashboard_view.py` — View Flet do dashboard (mobile-first) a partir de prototypes/: roda da vida, totais e botão de sync. (implementado)
- `app/views/dashboard/dashboard_view.py#construir_dashboard` — Monta a coluna do dashboard com a roda (desenhar_roda_dinamica) e cartões de progresso por eixo. (implementado)
## app/views/email — 7 nós (implementado 7) · modulos/app_views_email.md
- `app/views/email/__init__.py` — Marca o pacote de templates de e-mail das views; não contém lógica. (implementado)
- `app/views/email/relato.py` — Monta o HTML dos quatro tipos de relato (diário, semanal, mensal e anual) no estilo do e-mail atual, com funções … (implementado)
- `app/views/email/relato.py#agrupar_itens` — Agrupa os itens do relato por dia (diário e semanal) ou por semana ISO (mensal e anual), em ordem cronológica, … (implementado)
- `app/views/email/relato.py#assunto_relato` — Gera o assunto do e-mail do relato com o tipo e o rótulo do período, como 'BeePlanner · Relato semanal … (implementado)
- `app/views/email/relato.py#blocos_rotina` — Gera o HTML dos blocos de rotina por período (manhã, tarde e noite) do e-mail diário, com o espaço reservado … (implementado)
- +2 nós
## app/views/metas — 3 nós (implementado 3) · modulos/app_views_metas.md
- `app/views/metas/__init__.py` — Pacote da view de metas em Flet. (implementado)
- `app/views/metas/metas_view.py` — View Flet de metas (mobile-first) a partir de prototypes/: lista por eixo, edição e troca de eixos. (implementado)
- `app/views/metas/metas_view.py#construir_metas` — Monta a lista de metas agrupada por eixo com cartões, formulário de edição e ação de De-Para. (implementado)
## prototypes/view — 1 nó (implementado 1) · modulos/prototypes_view.md
- `prototypes/view/beeplanner.js` — JS compartilhado pelas páginas do protótipo (índice, dashboard, metas, tarefas e roda da vida), incluindo a data do cabeçalho em … (implementado)
## scripts/daily_ops — 2 nós (implementado 2) · modulos/scripts_daily_ops.md
- `scripts/daily_ops/seed_from_csv.py` — Script de carga que lê metas_12_areas.csv e popula o banco SQLite local do MVP com a configuração mestre da roda … (implementado)
- `scripts/daily_ops/seed_from_csv.py#rodar_seed` — Wrapper de compatibilidade: abre a conexão (se não dada) e delega a ler_csv_metas + importar_metas. (implementado)
## scripts/python — 10 nós (implementado 10) · modulos/scripts_python.md
- `scripts/python/Gerador_de_Calendário.py` — Módulo que gera a dimensão de calendário do ano e calcula a quantidade de dias-alvo de cada meta a partir … (implementado)
- `scripts/python/Gerador_de_Calendário.py#calculate_goal_target` — Calcula quantos dias uma meta deve ser cumprida no ano: metas diárias contam todos os dias do calendário, e metas … (implementado)
- `scripts/python/Gerador_de_Calendário.py#generate_calendar_dimension` — Gera um DataFrame com um registro por dia entre dois anos, com ano, mês, dia da semana (0 = segunda) … (implementado)
- `scripts/python/agenda_email.py` — Atalho que abre a view Flet de relato (abrir_janela); sem lógica própria. (implementado)
- `scripts/python/calc_metas_2026.py` — Script que calcula a quantidade de dias-alvo de 2026 para cada meta, lendo o CSV de metas do Notion e … (implementado)
- +5 nós
## tests/contract — 22 nós (implementado 22) · modulos/tests_contract.md
- `tests/contract/conftest.py` (implementado)
- `tests/contract/conftest.py#schemas_validos` (implementado)
- `tests/contract/conftest.py#validador` (implementado)
- `tests/contract/test_contrato_google_tasks.py` (implementado)
- `tests/contract/test_contrato_google_tasks.py#test_check_schema_dos_tres_schemas` (implementado)
- +17 nós
## tests/unit — 6 nós (implementado 6) · modulos/tests_unit.md
- `tests/unit/test_main.py` (implementado)
- `tests/unit/test_main.py#test_executar_chama_ft_app` (implementado)
- `tests/unit/test_main.py#test_main_configura_pagina_e_adiciona_dashboard` (implementado)
- `tests/unit/test_main.py#test_modulo_tem_guarda_main` (implementado)
- `tests/unit/test_main.py#test_navegacao_troca_view` (implementado)
- +1 nós
## tests/unit/config — 1 nó (implementado 1) · modulos/tests_unit_config.md
- `tests/unit/config/test_configuracao.py` (implementado)
## tests/unit/controllers — 21 nós (implementado 21) · modulos/tests_unit_controllers.md
- `tests/unit/controllers/test_calendario_controller.py` (implementado)
- `tests/unit/controllers/test_calendario_controller.py#test_mes_agrupa_itens_e_checkins_por_dia` (implementado)
- `tests/unit/controllers/test_calendario_controller.py#test_mes_fecha_conexao_em_erro` (implementado)
- `tests/unit/controllers/test_dashboard_controller.py` (implementado)
- `tests/unit/controllers/test_dashboard_controller.py#test_modulos_nao_importam_flet` (implementado)
- +16 nós
## tests/unit/database — 11 nós (implementado 11) · modulos/tests_unit_database.md
- `tests/unit/database/test_ddl_estrutura.py` (implementado)
- `tests/unit/database/test_ddl_estrutura.py#test_ddl_contem_exatamente_os_10_arquivos_na_ordem` (implementado)
- `tests/unit/database/test_ddl_estrutura.py#test_documentacao_lista_ordem_ddl_seeds_e_views` (implementado)
- `tests/unit/database/test_ddl_estrutura.py#test_documentacao_lista_views_em_ordem_de_dependencia` (implementado)
- `tests/unit/database/test_ddl_estrutura.py#test_schemas_antigos_nao_existem` (implementado)
- +6 nós
## tests/unit/models — 22 nós (implementado 22) · modulos/tests_unit_models.md
- `tests/unit/models/test_calendario.py` (implementado)
- `tests/unit/models/test_consulta.py` (implementado)
- `tests/unit/models/test_datas.py` (implementado)
- `tests/unit/models/test_de_para.py` (implementado)
- `tests/unit/models/test_de_para.py#test_destino_inexistente_levanta_value_error_antes_de_alterar` (implementado)
- +17 nós
## tests/unit/scripts — 16 nós (implementado 16) · modulos/tests_unit_scripts.md
- `tests/unit/scripts/test_calc_metas_2026.py` (implementado)
- `tests/unit/scripts/test_calc_metas_2026.py#test_alvo_75_percent_arredondado` (implementado)
- `tests/unit/scripts/test_calc_metas_2026.py#test_alvo_75_percent_arredondamento_bancario` (implementado)
- `tests/unit/scripts/test_calc_metas_2026.py#test_apenas_ano_2026_e_considerado` (implementado)
- `tests/unit/scripts/test_calc_metas_2026.py#test_colunas_originais_preservadas_e_novas_adicionadas` (implementado)
- +11 nós
## tests/unit/services — 14 nós (implementado 14) · modulos/tests_unit_services.md
- `tests/unit/services/test_calculo_logistico_service.py` (implementado)
- `tests/unit/services/test_calculo_logistico_service.py#test_adiciona_colunas_e_valores` (implementado)
- `tests/unit/services/test_calculo_logistico_service.py#test_ano_parametrizavel` (implementado)
- `tests/unit/services/test_calculo_logistico_service.py#test_metas_vazias` (implementado)
- `tests/unit/services/test_calculo_logistico_service.py#test_nao_altera_entrada` (implementado)
- +9 nós
## tests/unit/views — 32 nós (implementado 32) · modulos/tests_unit_views.md
- `tests/unit/views/test_dashboard_view.py` (implementado)
- `tests/unit/views/test_dashboard_view.py#test_botao_sync_chama_controller_e_mostra_mensagem` (implementado)
- `tests/unit/views/test_dashboard_view.py#test_monta_roda_com_valores_do_controller` (implementado)
- `tests/unit/views/test_dashboard_view.py#test_mostra_totais_e_cartoes_por_eixo` (implementado)
- `tests/unit/views/test_dashboard_view.py#test_roda_invalida_mostra_aviso_sem_canvas` (implementado)
- +27 nós
