# ETE_002 — Cálculo de metas

Status: rascunho (F06/T01) · Tipo: domínio · Fontes: `specs/contextoIA.md` (Arquitetura de Dados, RN), `specs/features/mvc-sdd-ampliado.md` (F09), `app/services/calculo_logistico_service.py#calcular_dias_alvo` (referência do cálculo atual; comando `app.controllers.metas_cli calcular`; origem histórica em `scripts/python/calc_metas_2026.py`, removido na F16; ver app/controllers/metas_cli.py / app.main)

## Objetivo

Definir como cada meta (`dim_metas`) recebe o total de dias do ano em que deve ser cumprida (`total_dias_100`) e o alvo de cumprimento de 75% (`alvo_75_percent`), que é o critério de sucesso do BeePlanner.

## Definições

- **`total_dias_100`**: quantidade de dias do ano em que a meta é aplicável, ou seja, 100% do esforço planejado.
- **`alvo_75_percent`**: quantidade mínima de check-ins para a meta ser considerada cumprida. Regra dos 75%.

## Regras

- **RN1 — Cálculo de `total_dias_100` por frequência.** Avaliado nesta ordem, com o calendário de 2026 (`dim_calendario`, `ano = 2026`):
  1. **Diária:** a frequência contém "diária" ou o detalhe contém "todo dia". `total_dias_100` = total de dias do ano.
  2. **Semanal com dias citados:** o detalhe cita um ou mais dias da semana (domingo a sábado). `total_dias_100` = quantidade de dias do calendário cujo dia da semana está entre os citados.
  3. **Fallback "2 semanal":** a frequência contém "2 semanal". `total_dias_100` = 104.
  4. **Fallback "mensal":** a frequência contém "mensal". `total_dias_100` = 12.
  5. **Senão:** `total_dias_100` = 0.
- **RN2 — Alvo de 75%.** `alvo_75_percent` = `round(total_dias_100 * 0.75)`.
  - O `round` do Python arredonda para o par mais próximo quando o valor termina em ,5 (ex.: `round(1.5) = 2`, `round(4.5) = 4`). Esse comportamento deve ser mantido na migração, até decisão contrária.
- **RN3 — Sucesso.** A meta é cumprida no ano quando o número de check-ins em `fact_execucoes` for maior ou igual a `alvo_75_percent`.

## Exemplos (ano de 2026)

2026 tem 365 dias e começa em quinta-feira. Em 2026 há 52 segundas, 52 quartas e 52 sextas.

| Meta | Frequência / detalhe | Regra | `total_dias_100` | `alvo_75_percent` |
|---|---|---|---|---|
| Meditar | diária | RN1.1 | 365 | `round(273.75)` = 274 |
| Ir à academia | semanal, "toda segunda" | RN1.2 | 52 | `round(39.0)` = 39 |
| Estudar inglês | semanal, "segunda, quarta e sexta" | RN1.2 | 156 | `round(117.0)` = 117 |
| Revisar finanças | "2 semanal" | RN1.3 | 104 | `round(78.0)` = 78 |
| Balanço mensal | "mensal" | RN1.4 | 12 | `round(9.0)` = 9 |
| Meta sem frequência válida | outra | RN1.5 | 0 | 0 |

Exemplo de arredondamento: uma meta com `total_dias_100` = 2 tem `alvo_75_percent` = `round(1.5)` = 2. Uma com 6 tem `round(4.5)` = 4.

## Pendências

- **Mapa de dias da semana (não decidido).** O cálculo atual (`calculo_logistico_service.py#calcular_dias_alvo`, origem em `scripts/python/calc_metas_2026.py`, removido na F16; ver app/controllers/metas_cli.py / app.main) mapeia os dias com base 0 e domingo = 0 (`sunday`/`domingo` = 0, `monday`/`segunda` = 1, ..., `saturday`/`sábado` = 6). A coluna `dia_semana` do calendário pode seguir o padrão ISO (segunda = 1, ..., domingo = 7). Nesse caso, o domingo nunca casa com o mapa (0 não existe no calendário ISO) e metas com "domingo" ficam com `total_dias_100` = 0. Esta fatia só registra a divergência. A correção (e qual padrão adotar) fica para decisão posterior, junto com a validação do conteúdo de `dim_calendario`.
- **Fallbacks estatísticos.** Os valores 104 (2 semanal) e 12 (mensal) são constantes fixas do script atual. Validar se devem permanecer como fallback ou virar cálculo a partir do calendário.
- **Correspondência por texto.** A detecção dos dias e frequências é feita por substring em texto livre (ex.: "segunda" dentro do detalhe). Está fora do escopo desta fatia e deve ser revisada na migração para `calculo_logistico_service.py` (F09).

## Fontes

- `specs/contextoIA.md`: `dim_metas` com `total_dias_100` e `alvo_75_percent`; regra dos 75% como critério de sucesso.
- `specs/features/mvc-sdd-ampliado.md`: F09 (`calculo_logistico_service.py` a partir de `scripts/python/calc_metas_2026.py`, com testes de caracterização antes da migração).
- `app/services/calculo_logistico_service.py#calcular_dias_alvo`: referência do cálculo atual, executada pelo comando `app.controllers.metas_cli calcular`.
- `scripts/python/calc_metas_2026.py` (nota histórica): função `calculate_targets` (linhas 8 a 29), origem do cálculo; removido na F16, ver app/controllers/metas_cli.py / app.main.
