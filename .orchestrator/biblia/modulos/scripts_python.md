# Módulo scripts/python

16 nós (implementado 16)

- `scripts/python/Gerador_de_Calendário.py` (modulo, implementado) — Módulo que gera a dimensão de calendário do ano e calcula a quantidade de dias-alvo de cada meta a partir da frequência declarada.
- `scripts/python/Gerador_de_Calendário.py#calculate_goal_target` (funcao, implementado) — Calcula quantos dias uma meta deve ser cumprida no ano: metas diárias contam todos os dias do calendário, e metas semanais contam os dias da semana citados no detalhe. · `def calculate_goal_target(meta_row, calendar_df, year=2026)`
- `scripts/python/Gerador_de_Calendário.py#generate_calendar_dimension` (funcao, implementado) — Gera um DataFrame com um registro por dia entre dois anos, com ano, mês, dia da semana (0 = segunda) e flag de fim de semana, base para o cálculo das metas. · `def generate_calendar_dimension(year_start, year_end)`
- `scripts/python/agenda_email.py` (modulo, implementado) — Aplicativo Tkinter que monta a agenda diária do BeePlanner em HTML, envia por e-mail via SMTP e grava o diário de bordo no PostgreSQL.
- `scripts/python/agenda_email.py#acao_botao_enviar` (funcao, implementado) — Handler do botão Enviar: valida destinatário, assunto e mensagem, chama o envio e fecha a janela quando o envio dá certo. · `def acao_botao_enviar()`
- `scripts/python/agenda_email.py#criar_template_mensagem` (funcao, implementado) — Monta o HTML do e-mail diário, com cabeçalho de data e blocos de rotina por período (ex.: manhã) com as atividades a registrar. · `def criar_template_mensagem()`
- `scripts/python/agenda_email.py#obter_data_formatada` (funcao, implementado) — Formata a data atual para o cabeçalho do e-mail, com número da semana ISO, dia do ano, dia da semana e hora. · `def obter_data_formatada()`
- `scripts/python/agenda_email.py#obter_dia_do_ano` (funcao, implementado) — Retorna o número do dia do ano corrente, usado para mostrar o progresso no ano (dia/365). · `def obter_dia_do_ano()`
- `scripts/python/agenda_email.py#processar_envio` (funcao, implementado) — Orquestra o envio: salva primeiro o diário no banco, para não perder dados se o e-mail falhar, depois envia a mensagem por SMTP e retorna sucesso com a mensagem de status. · `def processar_envio(destinatario, assunto, mensagem_html)`
- `scripts/python/agenda_email.py#salvar_no_banco` (funcao, implementado) — Grava o diário do dia na tabela diario_bordo do PostgreSQL, usando ON CONFLICT para permitir editar a ata do mesmo dia. · `def salvar_no_banco(texto_html)`
- `scripts/python/calc_metas_2026.py` (modulo, implementado) — Script que calcula a quantidade de dias-alvo de 2026 para cada meta, lendo o CSV de metas do Notion e o calendário gerado em CSV.
- `scripts/python/calc_metas_2026.py#calculate_targets` (funcao, implementado) — Lê o CSV de metas e o calendário, filtra o ano de 2026 e calcula a quantidade-alvo de cada meta conforme a frequência e os dias da semana citados. · `def calculate_targets(notion_csv, calendar_csv)`
- `scripts/python/generate_calendar.py` (modulo, implementado) — Script que gera o CSV da dimensão de calendário para um intervalo de anos, com dia da semana no padrão SQL (domingo = 0) e flags de fim de semana e ano bissexto.
- `scripts/python/generate_calendar.py#generate_calendar_csv` (funcao, implementado) — Cria o DataFrame diário do intervalo, adiciona colunas de data, dia da semana (domingo = 0), fim de semana e bissexto, e salva o resultado em CSV. · `def generate_calendar_csv(start_year, end_year, filename="dim_calendario.csv")`
- `scripts/python/gerar_data_padrao.py` (modulo, implementado) — Módulo utilitário que formata a data e hora atuais em português do Brasil, tentando configurar a localidade pt_BR para os nomes de dias e meses.
- `scripts/python/gerar_data_padrao.py#formatar_data_hora_atual` (funcao, implementado) — Define a localidade pt_BR (com fallback para 'Portuguese_Brazil' no Windows) e retorna a data e hora atuais formatadas para exibição. · `def formatar_data_hora_atual()`
