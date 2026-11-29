# ETE_003 — Calendário

Status: rascunho (F06/T02) · Tipo: domínio · Fontes: `specs/contextoIA.md` (Arquitetura de Dados), `specs/features/relatos-periodicos.md` (Decisões tomadas 2 e 3, Testes)

## Objetivo

Definir a dimensão de datas (`dim_calendario`) e as regras de calendário usadas por todo o BeePlanner: dia da semana ISO, fim de semana, ano bissexto e semana do ano ISO 8601, com resultado idêntico em Linux e Windows e em Python, JavaScript e SQL.

## Modelo de dados

| Coluna de `dim_calendario` | Tipo | Regra |
|---|---|---|
| `data` | date | Chave. Um registro por dia. |
| `ano` | int | Ano civil da data. |
| `mes` | int | 1 a 12. |
| `dia` | int | 1 a 31. |
| `dia_do_ano` | int | 1 a 365 (366 em ano bissexto). |
| `dia_semana` | int | ISO: 1 = segunda … 7 = domingo (RN1). |
| `fim_de_semana` | bool | Verdadeiro quando `dia_semana` é 6 ou 7 (RN2). |
| `bissexto` | bool | Verdadeiro quando o `ano` é bissexto (RN3). |
| `ano_iso` | int | Ano da semana ISO (pode diferir de `ano` nas bordas). |
| `semana_iso` | int | 1 a 52 ou 53 (RN4). |
| `rotulo_semana` | text | `AAAA-Www`, ex.: `2026-W48` (RN5). |

- Os nomes finais das colunas ficam a critério do builder; as regras abaixo não.
- A dimensão é gerada por `Gerador_de_Calendário.py`, `generate_calendar.py` e o CSV `dim_calendario`, todos seguindo estas regras.

## Regras

- **RN1 — Dia da semana ISO.** Segunda = 1, terça = 2, …, sábado = 6, domingo = 7.
  - Python: `date.isoweekday()`. SQL: `EXTRACT(ISODOW FROM ...)`.
  - Não usar `weekday()` (0 = segunda) nem `DOW` (0 = domingo).
- **RN2 — Fim de semana.** `fim_de_semana = dia_semana IN (6, 7)`.
- **RN3 — Ano bissexto.** O ano é bissexto quando é divisível por 4 e não por 100, ou quando é divisível por 400.
- **RN4 — Semana ISO 8601.** A semana começa na segunda-feira. A semana 1 do ano ISO é a que contém a primeira quinta-feira do ano (equivalentemente, a que contém 4 de janeiro). Um ano ISO tem 52 ou 53 semanas.
  - Python: `date.isocalendar()`; nunca `strftime('%U')` nem `'%V'`.
  - SQL: `EXTRACT(ISOYEAR ...)`, `EXTRACT(WEEK ...)`, `to_char(..., 'IYYY-IW')`.
  - JS: função ISO própria em `demo/view/beeplanner.js`.
  - `gerar_data_padrao.py` e `beeplanner.js` deixam de usar `%U`.
  - A regra `regra:semana-do-ano-domingo` é substituída por "semana ISO".
- **RN5 — Rótulo da semana.** `AAAA-Www`, onde `AAAA` é o **ano ISO** (não o ano civil) e `ww` é a semana ISO com dois dígitos.

## Exemplos

- **29/12/2025 (segunda-feira).** `dia_semana = 1`, `ano = 2025`, `ano_iso = 2026`, `semana_iso = 1`, rótulo `2026-W01`.
- **01/01/2027 (sexta-feira).** `dia_semana = 5`, `ano = 2027`, `ano_iso = 2026`, `semana_iso = 53`, rótulo `2026-W53`.
- **2026 tem 53 semanas.** 01/01/2026 é quinta-feira, logo o ano ISO 2026 vai de 29/12/2025 a 03/01/2027.
- **29/11/2026 (domingo).** `dia_semana = 7`, `fim_de_semana = verdadeiro`, rótulo `2026-W48`.
- **Bissexto.** 2024 e 2000 são bissextos; 2026 e 1900 não são. 29/02/2024 tem `dia_do_ano = 60`.

## Pendências

- Intervalo de anos coberto pela `dim_calendario` não consta nas fontes. Definir na fase de banco.

## Fontes

- `specs/contextoIA.md`: Arquitetura de Dados (star schema adaptado).
- `specs/features/relatos-periodicos.md`: Decisões tomadas 2 (semana ISO 8601) e 3 (dia da semana ISO); Testes (bordas ISO).
