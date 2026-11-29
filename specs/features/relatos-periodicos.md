# Relatos periódicos do BeePlanner — design

Data: 2026-11-29 · Status: rascunho para aprovação

## Intenção

`scripts/python/agenda_email.py` (removido na F16; ver app/controllers/metas_cli.py / app.main) nasceu como um jeito de guardar a ata do dia: uma janela Tkinter monta um HTML, grava em `diario_bordo` (PostgreSQL) e envia por SMTP. Ele passa a ser **o script padrão de envio de relatos**, em quatro tipos: **diário, semanal, mensal e anual**. Cada relato informa **as tarefas e os eventos do período e o status de cada um**.

## Objetivos

- Um só código de relatos, usado por duas portas de entrada: a **janela** (envio manual) e a **linha de comando** (envio agendado).
- Tarefas e eventos vêm do **Google Tasks e do Google Calendar**, sincronizados para o **PostgreSQL**. O relato lê só do banco.
- Datas iguais em **Linux e Windows**, em Python, JavaScript e SQL.
- Ter testes `pytest` que rodam sem banco, sem rede e sem janela.

## Fora do escopo

- Editar tarefas ou eventos pelo BeePlanner. O Google continua sendo a fonte.
- Indicadores de metas (percentual contra o alvo de 75%) no relato. Isso pode vir depois.
- Instalar o agendamento no sistema operacional. A spec entrega só o comando e exemplos de cron e do Agendador de Tarefas.

## O que seria um fracasso

- O relato da mesma semana sair diferente no Linux e no Windows.
- Perder a ata do dia porque o e-mail falhou.
- O agendador ficar parado esperando uma janela.

## Decisões tomadas

1. **Banco: PostgreSQL**, o único. O `scripts/daily_ops/seed_from_csv.py` (removido na F16; ver app/controllers/metas_cli.py / app.main) sai do SQLite e grava no Postgres, usando `dim_metas.subcategoria_id` como na tabela de lá.
2. **Semana do ano: ISO 8601** (começa na segunda; a semana 1 contém a primeira quinta-feira).
   - Python: `date.isocalendar()`, nunca `strftime('%U')` ou `'%V'`.
   - SQL: `EXTRACT(ISOYEAR/WEEK ...)`, `to_char(..., 'IYYY-IW')`.
   - JS: uma função ISO própria em `demo/view/beeplanner.js`.
   - `gerar_data_padrao.py` e `beeplanner.js` deixam o `%U`.
   - Regra da bíblia `regra:semana-do-ano-domingo` substituída por "semana ISO".
3. **Dia da semana: ISO**, segunda = 1 … domingo = 7.
   - Python: `isoweekday()`. SQL: `ISODOW`.
   - Vale para `Gerador_de_Calendário.py`, `generate_calendar.py` e o CSV `dim_calendario`.
4. **Fonte das tarefas e dos eventos: Google, sincronizado por Python.** Hoje `scripts/apps_script/google_tasks_sync.gs` (removido na F16; ver app/controllers/metas_cli.py / app.main) só faz `appendRow` numa planilha e não alcança o Postgres, que roda em `localhost`. Ele é substituído por `relatos/sync_google.py`, que lê as APIs do Google Tasks e do Google Calendar e grava direto no Postgres.
   - Roda no Linux e no Windows pelo mesmo agendador, logo antes de cada relato.
   - O banco não fica exposto.
   - Na primeira vez, o usuário autoriza a conta Google no navegador (OAuth de app instalado; token salvo localmente e fora do git).
   - O `.gs` fica marcado como obsoleto. As alternativas descartadas foram a planilha como intermediária (duas peças e dois horários) e o Apps Script gravando via JDBC (banco exposto na internet).
5. **Envio: manual e automático**, sobre a mesma lógica.
6. **Organização do código: pacote `scripts/python/relatos/`** (abordagem 1, abaixo).

## Abordagens consideradas

- **1. Pacote de módulos pequenos (escolhida).** Período, consulta, modelo HTML, envio e as duas entradas ficam separados. Dá para testar cada parte sem efeitos colaterais, e a janela e o agendador usam o mesmo código.
- **2. Tudo no `agenda_email.py`, com opções.** É a menor mudança, mas mistura UI, banco e SMTP e dificulta os testes.
- **3. Relatos montados em views SQL.** As consultas são rápidas, mas a lógica fica dividida entre SQL e Python, e os testes exigem um banco no ar.

## Desenho

### Dados (PostgreSQL)

Tabela nova `fact_itens_agenda` (o nome final fica a critério do builder):

| coluna | tipo | nota |
|---|---|---|
| id | serial PK | |
| origem | text | `google_tasks` ou `google_calendar` |
| id_externo | text | id no Google; `UNIQUE (origem, id_externo)` para upsert |
| tipo | text | `tarefa` ou `evento` |
| titulo | text | |
| data | date | data local do item: prazo da tarefa, dia do evento de dia inteiro ou dia de início do evento |
| inicio | timestamptz null | só para eventos com horário |
| fim | timestamptz null | só para eventos com horário |
| status | text | `pendente`, `concluida`, `cancelada` |
| concluida_em | timestamptz null | |
| meta_id | int null FK `dim_metas` | quando a tarefa é check-in de meta |
| atualizado_em | timestamptz | |

- Mapeamento proposto:
  - Tasks: `needsAction` → `pendente` e `completed` → `concluida`.
  - Calendar: `cancelled` → `cancelada`; o resto, `pendente` até o fim do evento e `concluida` depois.
- **Datas e fusos:** tarefas e eventos de dia inteiro guardam só `data`.
  - O prazo do Tasks chega como meia-noite UTC; usar a parte de data como está, sem converter de fuso.
  - Eventos com horário guardam `data` (local) e `inicio`/`fim` com fuso.
  - O período do relato filtra por `data` local, com o fuso `TZ_RELATO` do `.env` (padrão `America/Sao_Paulo`).
- **Eventos recorrentes:** uma linha por ocorrência (`singleEvents=true`). O `id_externo` é o id da instância.
- **Relação com `fact_execucoes`:** a tabela nova é a fonte das tarefas e dos eventos. Ao concluir uma tarefa cujo título é igual a `dim_metas.titulo` (comparação exata, sem diferenciar maiúsculas e ignorando espaços nas pontas), o sync também grava o check-in em `fact_execucoes` e preenche `meta_id`. Assim seguem valendo:
  - a regra `UNIQUE (meta_id, data_conclusao)`;
  - o painel `vw_dashboard_final`.

### Sync (`relatos/sync_google.py`)

- **Escopo:** todas as listas do Google Tasks e a agenda principal do Calendar. Outras agendas entram por `GOOGLE_CALENDARIOS` no `.env`.
- **Primeira execução:** carga desde 1º de janeiro do ano corrente.
- **Execuções seguintes:** incremental, pelo que mudou desde o último sync (guardar o marcador no banco).
- **Upsert** por `(origem, id_externo)`. Cancelamentos e conclusões atualizam o status. Nada é apagado.
- **Comando:** `python -m relatos sync`. A CLI de relatos roda o sync antes de montar o relato, a menos que se passe `--sem-sync`.

### Pacote `scripts/python/relatos/` (removido na F16; ver app/controllers/metas_cli.py / app.main)

- `periodo.py`: `periodo(tipo, referencia) -> (inicio, fim, rotulo)` para os quatro tipos.
  - Diário = o dia; semanal = semana ISO de segunda a domingo; mensal = o mês; anual = o ano.
  - Os rótulos usam a semana ISO (ex.: `2026-W48`).
- `datas.py`: as funções ISO usadas por todos (semana, dia da semana, dia do ano).
- `consulta.py`: lê os itens do período no Postgres e devolve dados simples.
- `modelo.py`: monta o HTML de cada tipo.
  - Cabeçalho com o período e o resumo de contagem por status.
  - Lista de tarefas e eventos agrupada por dia (diário/semanal) ou por semana (mensal/anual), com o status de cada item.
  - O diário mantém os blocos de rotina e o espaço da ata de hoje.
- `envio.py`: SMTP com as credenciais do `.env`.
  - **Só a janela grava a ata** em `diario_bordo`, e sempre **antes** de enviar (regra existente).
  - O envio automático (CLI) nunca grava nem sobrescreve a ata. Ele só monta o relato e envia. Se já houver ata do dia, ela entra no corpo do relato diário como leitura.
- `cli.py`: `python -m relatos --periodo diario|semanal|mensal|anual [--data AAAA-MM-DD] [--para email] [--simular]`.
  - `--simular` gera o HTML sem enviar.
  - Código de saída diferente de zero em caso de falha, para o agendador perceber.
- `janela.py`: a janela Tkinter atual, com a escolha do tipo de relato e do destinatário.
- `scripts/python/agenda_email.py` (removido na F16; ver app/controllers/metas_cli.py / app.main): continua existindo como atalho que abre a janela.

### Configuração (`.env`)

- `EMAIL_DESTINATARIO`: um ou mais endereços separados por vírgula.
- `TZ_RELATO`.
- As credenciais SMTP e Postgres que já existem.
- Atualizar o `example.env`.

### Agendamento (documentado, não instalado)

- Diário toda noite, semanal no domingo à noite, mensal no dia 1º, anual em 1º de janeiro, sempre referentes ao período que terminou.
- Exemplos de cron (Linux) e do Agendador de Tarefas (Windows) no README.

### Testes

- `pytest -q` na raiz, sem banco nem rede.
- Testes de `periodo`/`datas` com bordas ISO: 29/12/2025 é da semana 2026-W01; 2026 tem 53 semanas; 01/01/2027 é da semana 2026-W53.
- Testes de `modelo` com itens fictícios de cada status.
- Teste de `envio` com SMTP e banco substituídos, verificando que a ata é gravada antes do envio.

## A critério do builder

- O nome final da tabela, os índices e a forma da migração SQL.
- O visual do HTML, mantendo o estilo do e-mail atual.
- A biblioteca cliente do Google e onde guardar o token OAuth, fora do git.
- A ordem das fases, sugerida assim:
  1. datas ISO e testes;
  2. banco e seed no Postgres;
  3. sync em Python;
  4. pacote de relatos;
  5. CLI e janela.

## Decisões tomadas pelo designer (para conferir)

Estas respostas surgiram na revisão e foram decididas por mim, sem consulta. Confira:

- **Diário automático:** não grava ata. Só a janela grava.
- **Metas:** casam por título exato com `dim_metas.titulo`, e a `fact_execucoes` continua sendo alimentada.
- **Escopo do sync:** todas as listas do Tasks e a agenda principal, com carga desde 1º de janeiro.
- **Datas:** coluna `date` para itens sem horário.
- **Eventos recorrentes:** uma linha por ocorrência.
- **Destinatário:** `EMAIL_DESTINATARIO` no `.env`, editável na janela.
