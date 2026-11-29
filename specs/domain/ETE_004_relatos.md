# ETE_004 — Relatos periódicos

Status: rascunho (F06/T02) · Tipo: domínio · Fontes: `specs/contextoIA.md` (Integrações, `diario_bordo`), `specs/features/relatos-periodicos.md`

## Objetivo

Definir os relatos periódicos do BeePlanner (diário, semanal, mensal e anual): o período coberto por cada tipo, a referência de data, quem pode gravar a ata em `diario_bordo`, a ordem sync → relato e o comportamento em erro. Um só código atende a janela (envio manual) e a linha de comando (envio agendado).

## Modelo de dados

| Tabela | Papel |
|---|---|
| `fact_itens_agenda` (nome final a critério do builder) | Tarefas (Google Tasks) e eventos (Google Calendar) sincronizados. Fonte do relato. |
| `diario_bordo` | Ata textual qualitativa do dia. Gravada só pela janela (RN3). |
| `dim_metas` / `fact_execucoes` | Check-ins de metas alimentados pelo sync quando o título da tarefa concluída casa com a meta. |

- Status de cada item: `pendente`, `concluida` ou `cancelada`.
- O período filtra pela coluna `data` local, no fuso `TZ_RELATO` do `.env` (padrão `America/Sao_Paulo`).
- Semana e rótulos seguem ETE_003 (semana ISO 8601, rótulo `AAAA-Www`).

## Regras

- **RN1 — Períodos.** `periodo(tipo, referencia) -> (inicio, fim, rotulo)`, com `inicio` e `fim` inclusivos:
  - **diário:** o próprio dia da referência;
  - **semanal:** a semana ISO que contém a referência, de segunda a domingo;
  - **mensal:** o mês civil que contém a referência, do dia 1 ao último dia;
  - **anual:** o ano civil que contém a referência, de 01/01 a 31/12.
- **RN2 — Referência.** Com `--data AAAA-MM-DD`, a referência é essa data, e o período é o que a contém (RN1). Sem `--data`, a referência padrão está em aberto (ver Pendências); a implementação não deve fixá-la antes dessa decisão.
- **RN3 — Ata só pela janela, antes do envio.** Só a view manual (janela) grava a ata em `diario_bordo`, e sempre **antes** de enviar o e-mail. Se o envio falhar, a ata já está gravada.
- **RN4 — Automático nunca grava.** O envio automático (CLI) nunca grava nem sobrescreve a ata. Ele só monta o relato e envia. Se já houver ata do dia, ela entra no corpo do relato diário apenas como leitura.
- **RN5 — Sync antes do relato.** A CLI roda o sync Google → PostgreSQL (`python -m relatos sync`) antes de montar o relato, a menos que receba `--sem-sync`. O relato lê só do banco.
- **RN6 — Saída em erro.** A CLI termina com código de saída diferente de zero em qualquer falha (sync, consulta, montagem ou envio), para o agendador perceber. `--simular` gera o HTML sem enviar.
- **RN7 — Conteúdo.** Cabeçalho com o período e a contagem por status; itens agrupados por dia (diário/semanal) ou por semana ISO (mensal/anual), cada um com seu status.

## Exemplos

Todos com `--data` explícito, conforme RN2.

- **Diário.** `--periodo diario --data 2026-11-29` → de 29/11/2026 a 29/11/2026, rótulo do dia 29/11/2026.
- **Semanal na borda do ano.** `--periodo semanal --data 2026-01-01` → de 29/12/2025 a 04/01/2026, rótulo `2026-W01`.
- **Semanal no domingo.** `--periodo semanal --data 2026-11-29` → de 23/11/2026 a 29/11/2026, rótulo `2026-W48`.
- **Mensal.** `--periodo mensal --data 2026-02-15` → de 01/02/2026 a 28/02/2026.
- **Anual.** `--periodo anual --data 2026-07-10` → de 01/01/2026 a 31/12/2026.
- **E-mail falha na janela.** A ata é gravada em `diario_bordo`, o envio falha; a ata permanece gravada (RN3).
- **E-mail falha na CLI.** Nada é gravado em `diario_bordo`; a CLI sai com código != 0 (RN4, RN6).
- **Já existe ata e roda o diário automático.** A ata aparece no corpo como leitura e não é alterada (RN4).

## Pendências

- **Referência padrão sem `--data`.** A fonte diz só que os relatos agendados são "sempre referentes ao período que terminou", com horários sugeridos que não fecham numa regra única: diário "toda noite" e semanal "no domingo à noite" apontam para o período em curso que termina naquele dia; mensal "no dia 1º" e anual "em 1º de janeiro" apontam para o período anterior ao dia do disparo. Decidir uma das opções antes da implementação:
  1. referência = data do disparo (em `TZ_RELATO`), e o agendamento de mensal/anual passa para o último dia do período, à noite; ou
  2. referência = véspera do disparo, e o agendamento de diário/semanal passa para logo após a meia-noite (segunda-feira, no semanal).
- Nome final da tabela de itens de agenda: a critério do builder.

## Fontes

- `specs/contextoIA.md`: Integrações (Ata Diária via SMTP) e `diario_bordo`.
- `specs/features/relatos-periodicos.md`: Decisões tomadas 2, 4 e 5; Desenho (Dados, Sync, Pacote `relatos`, Agendamento); Decisões tomadas pelo designer.
