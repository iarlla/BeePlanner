# Módulo Conceitos

33 nós (planejado 15, implementado 18)

- `contrato:api-google` (contrato, planejado) — APIs Google Tasks (todas as listas, tasks.list com showCompleted/showHidden e updatedMin) e Calendar (agenda principal + extras, events.list singleEvents=true), via OAuth de app instalado.
- `contrato:cli-relatos` (contrato, planejado) — python -m app.controllers.relatos_cli --periodo diario|semanal|mensal|anual [--data AAAA-MM-DD] [--para email] [--simular] [--sem-sync]; python -m app.controllers.relatos_cli sync. Roda a partir da raiz. --simular gera HTML sem enviar; erro → saída != 0.
- `contrato:csv-dim-calendario` (contrato, implementado) — CSV dim_calendario.csv gerado por generate_calendar: data, ano, mês, dia da semana ISO (segunda=1 ... domingo=7), fim de semana, bissexto.
- `contrato:csv-metas-12-areas` (contrato, implementado) — CSV metas_12_areas.csv consumido pelo seed: area, titulo, frequencia_id, total_dias_100, alvo_75_percent.
- `contrato:csv-metas-notion` (contrato, implementado) — CSV exportado do Notion (data/raw/notion_metas_export.csv): colunas Meta, Categoria, Frequência (ex.: '2 Semanal'), Roda da vida, Status, Week/day/month etc.
- `contrato:email-agenda-diaria` (contrato, implementado) — Variante diária de contrato:email-relato-periodico: cabeçalho de data ISO, blocos de rotina por período e espaço da ata do dia, enviado via SMTP com credenciais do .env.
- `contrato:email-relato-periodico` (contrato, planejado) — E-mail HTML de relato diário/semanal/mensal/anual: cabeçalho com período e rótulo ISO, resumo de contagem por status, itens agrupados por dia (diário/semanal) ou semana (mensal/anual); o diário mantém rotina e ata.
- `contrato:env-relatos` (contrato, planejado) — Chaves do .env: DB_*, EMAIL_ADDRESS, EMAIL_APP_PASSWORD, EMAIL_DESTINATARIO (lista por vírgula), TZ_RELATO (padrão America/Sao_Paulo), GOOGLE_CALENDARIOS (agendas extras), caminho do token OAuth fora do git.
- `entidade:configuracao-roda` (entidade, implementado) — Configuração mestre da roda da vida (nome, mínimo e máximo de eixos) e seus eixos em dim_eixos (schema QUADRANTE). O seed no Postgres deixa de gravá-la e usa dim_metas.subcategoria_id.
- `entidade:diario-bordo` (entidade, implementado) — Tabela PostgreSQL diario_bordo: uma ata diária com data, dia do ano e semana ISO, texto HTML e campos futuros de sentimento e tags. Gravada só pela janela.
- `entidade:dim-calendario` (entidade, implementado) — Dimensão de tempo: um registro por dia com ano, mês, dia da semana ISO (1=seg ... 7=dom, via ISODOW), fim de semana e bissexto.
- `entidade:dim-frequencias` (entidade, implementado) — Catálogo de frequências das metas (diária, semanal, mensal...) usado no cálculo dos dias-alvo.
- `entidade:dim-metas` (entidade, implementado) — Dimensão de metas: título, eixo/subcategoria, frequência, nível de realidade, total_dias_100 e alvo_75_percent.
- `entidade:fact-execucoes` (entidade, implementado) — Fato de execuções: check-in de uma meta numa data, com fonte de origem (padrão Google Tasks); alimentado pelo sync quando uma tarefa concluída casa com o título da meta.
- `entidade:itens-agenda` (entidade, planejado) — Tabela fact_itens_agenda: tarefas e eventos do Google (origem, id_externo único por origem, tipo, titulo, data local, inicio/fim, status, concluida_em, meta_id, atualizado_em). Uma linha por ocorrência de evento recorrente.
- `entidade:sync-google-estado` (entidade, planejado) — Tabela de marcadores do sync (uma linha por fonte: lista de tarefas ou agenda), com o instante/sync token da última execução para o modo incremental.
- `regra:alvo-75-porcento` (regra, implementado) — A meta anual é cumprida com 75% dos dias-alvo: alvo_75_percent = round(total_dias_100 * 0.75).
- `regra:automatico-nao-grava-ata` (regra, planejado) — Só a janela grava a ata em diario_bordo (antes do envio). O envio pela CLI nunca grava nem sobrescreve a ata; no diário, a ata existente entra só como leitura.
- `regra:checkin-meta-por-titulo` (regra, planejado) — Tarefa concluída cujo título (trim, sem diferenciar maiúsculas) é igual a dim_metas.titulo gera check-in em fact_execucoes e preenche meta_id, respeitando um check-in por meta/dia.
- `regra:data-local-itens` (regra, planejado) — Tarefas e eventos de dia inteiro guardam só data (prazo do Tasks: parte de data sem converter fuso); eventos com horário guardam data local em TZ_RELATO mais inicio/fim com fuso.
- `regra:dia-semana-domingo-zero` (regra, implementado) — OBSOLETA: substituída por regra:dia-semana-iso (segunda = 1 ... domingo = 7). Remover este nó após a fase F01.
- `regra:dia-semana-iso` (regra, planejado) — Dia da semana é ISO: segunda = 1 ... domingo = 7 (Python isoweekday, SQL ISODOW), no calendário gerado, no CSV e no banco.
- `regra:dias-alvo-por-frequencia` (regra, implementado) — total_dias_100 vem da frequência: diária conta todos os dias do ano; semanal conta só os dias da semana citados no detalhe da meta.
- `regra:periodos-relato` (regra, planejado) — Períodos dos relatos: diário = o dia; semanal = semana ISO de segunda a domingo; mensal = o mês civil; anual = o ano civil. Filtro sempre pela data local em TZ_RELATO.
- `regra:roda-3-a-12-eixos` (regra, implementado) — A roda da vida (teia de aranha) tem de 3 a 12 eixos, um por área cadastrada; abaixo de 3 não se desenha polígono.
- `regra:salvar-antes-de-enviar` (regra, implementado) — Na janela, o diário é gravado no banco antes do envio SMTP, para não perder o registro se o e-mail falhar. O envio automático não grava ata.
- `regra:semana-do-ano-domingo` (regra, implementado) — OBSOLETA: substituída por regra:semana-iso (relatos periódicos). Não usar %U; remover este nó após a fase F01.
- `regra:semana-iso` (regra, planejado) — Semana do ano é ISO 8601 (início na segunda; semana 1 contém a 1a quinta). Python usa date.isocalendar() (nunca %U/%V), SQL usa ISOYEAR/IW, JS usa semanaIso própria; rótulo AAAA-Www.
- `regra:status-itens-agenda` (regra, planejado) — Status: Tasks needsAction→pendente, completed→concluida; Calendar cancelled→cancelada, demais pendente até o fim do evento e concluida depois.
- `regra:sync-antes-do-relato` (regra, planejado) — A CLI de relatos roda o sync do Google antes de montar o relato, salvo com --sem-sync; falha do sync ou do envio dá código de saída diferente de zero.
- `regra:sync-upsert-sem-apagar` (regra, planejado) — Sync grava por upsert em (origem, id_externo); cancelamentos e conclusões só atualizam status; nada é apagado. 1a carga desde 1/jan do ano corrente, depois incremental pelo marcador salvo.
- `regra:um-checkin-por-meta-dia` (regra, implementado) — No máximo uma execução por meta por dia (UNIQUE meta_id, data_conclusao) em fact_execucoes.
- `regra:uma-ata-por-dia` (regra, implementado) — Só existe um diário de bordo por data; reenviar no mesmo dia atualiza a ata (upsert por data_diario).
