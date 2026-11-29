# Blueprint: Dashboard da Roda da Vida

Este documento descreve o dashboard do BeePlanner como ele existe hoje: uma tela Flet
(mobile-first) que mostra o progresso anual das metas na Roda da Vida. Para rodar o
app, veja [Executar o projeto](04_executar_projeto.md). Para os demais guias, veja o
[índice da documentação](README.md) e o [README da raiz](../README.md).

## 1. Visão geral

O dashboard tem três peças, todas em Python:

| Camada | Arquivo | Símbolo |
| --- | --- | --- |
| Controller | `app/controllers/dashboard_controller.py` | `DashboardController.resumo(ano)` |
| View | `app/views/dashboard/dashboard_view.py` | `construir_dashboard(controller, sync=None)` |
| Componente | `app/views/components/roda_da_vida.py` | `desenhar_roda_dinamica(quantidade_eixos, ...)` |

A tela é aberta pelo entrypoint `app/main.py` (`python -m app.main`), que cria os
controllers e a navegação entre dashboard, metas e relato.

## 2. Controller: `DashboardController.resumo(ano)`

O controller recebe uma fábrica de conexão e, a cada chamada de `resumo(ano)`, abre a
conexão, lê os dados e a fecha (mesmo em caso de erro). Ele **não consulta as views
SQL**: usa duas funções de model que leem as tabelas diretamente.

- `listar_metas(conn)` (`app/models/meta.py`): lê `dim_metas`, incluindo `eixo_id` e
  `alvo_75_percent`.
- `contar_por_meta(conn, ano)` (`app/models/execucao.py`): conta os check-ins do ano
  em `fact_execucoes`, por `meta_id`.

Com isso, o controller:

1. Soma, para todas as metas, os check-ins (`total_checkins`) e os alvos
   (`total_alvo`, soma de `alvo_75_percent`).
2. Agrupa por `eixo_id` as metas que têm eixo (as sem eixo entram só nos totais).
3. Ordena os eixos por `eixo_id` e mantém no máximo 12.
4. Calcula o percentual de cada eixo e o percentual geral com a mesma regra:
   `min(1.0, check-ins / alvo_75_percent)`, e 0 quando o alvo é 0. Ou seja, o
   progresso de um eixo é `min(1.0, checkins / alvo)` e o geral é
   `min(1.0, total_checkins / total_alvo)`, valendo 0 quando `total_alvo` é 0.
   O valor vai de 0.0 a 1.0 (exibido como 0% a 100%, limitado a 100%).

O retorno é um dicionário:

```python
{
    "ano": 2026,
    "eixos": [{"eixo_id": 1, "checkins": 40, "alvo": 60, "percentual": 0.67}, ...],
    "total_checkins": 120,
    "total_alvo": 300,
    "percentual": 0.4,
    "roda_valida": True,  # True quando há de 3 a 12 eixos
}
```

## 3. View: `construir_dashboard`

`construir_dashboard(controller, sync=None)` chama `controller.resumo` com o ano atual e
monta uma coluna rolável com:

1. Título "BeePlanner" e o lema do projeto.
2. Botão **Sincronizar agora** (só quando um `SyncController` é passado), com a mensagem
   de sucesso ou erro logo abaixo.
3. Cartão **Média de Rumo**: alvo global de 75%, percentual geral e
   `Check-ins no ano: total_checkins / total_alvo`.
4. **Roda da Vida (Balanceamento)**: um canvas de 300x300 desenhado por
   `desenhar_roda_dinamica`, com o percentual de cada eixo como valor.
5. **Progresso por eixo**: um cartão por eixo com `Eixo N`, o percentual sobre 75%, uma
   barra de progresso e o texto `X de Y check-ins`.

### Aviso de roda inválida

Se `roda_valida` for falso (ou o número de eixos estiver fora de 3 a 12), a roda não é
desenhada. No lugar dela aparece o aviso:

> Cadastre metas em 3 a 12 eixos para ver a Roda da Vida (há N).

Os cartões de progresso por eixo continuam aparecendo.

## 4. Componente: `desenhar_roda_dinamica`

```python
desenhar_roda_dinamica(quantidade_eixos, raio=100, centro_x=150, centro_y=150, valores=None) -> list
```

- Aceita de **3 a 12 eixos**, um por área cadastrada. Fora dessa faixa levanta
  `ValueError` (abaixo de 3 eixos não há polígono para desenhar).
- Se `valores` for passado, precisa ter um valor por eixo; senão, `ValueError`.
- Desenha uma linha do centro até a borda de cada eixo (o primeiro aponta para cima) e
  a teia ligando as bordas.
- Com `valores` (0 a 1, limitados a essa faixa), acrescenta o polígono de progresso
  preenchido em âmbar semitransparente.
- Devolve a lista de shapes de `flet.canvas`, usando a API atual do Flet (`ft.Colors`).

## 5. Base de dados: as views SQL

As views ficam em `database/views/` e não são lidas pelo dashboard Flet; servem para
consultas e análises direto no PostgreSQL. A ordem de criação é
`vw_expectativa_metas` → `vw_radar_roda_da_vida` → `vw_dashboard_final`.

### `vw_expectativa_metas` (`database/views/vw_expectativa_metas.sql`)

Uma linha por meta e ano. Junta `dim_metas`, `dim_frequencias` e `dim_calendario` e conta
os dias-alvo conforme o tipo de frequência: `DIARIO` (todos os dias), `SEMANAL` (dias da
semana listados na frequência), `MENSAL` (o dia do mês) e `ESPECIFICO` (ex.: 1º domingo).

| Coluna | Significado |
| --- | --- |
| `meta_id`, `titulo` | Identificação da meta |
| `ano` | Ano do calendário |
| `total_dias_100` | Quantidade de dias-alvo no ano (100%) |
| `alvo_75_percent` | `ROUND(total_dias_100 * 0.75)` |

### `vw_radar_roda_da_vida` (`database/views/vw_radar_roda_da_vida.sql`)

Uma linha por configuração da roda e eixo. Parte de `dim_eixos` e `configuracao_roda`
(DDL em `database/ddl/08_configuracao_roda.sql` e `database/ddl/09_dim_eixos.sql`), liga
as metas por `dim_metas.eixo_id` e as execuções de `fact_execucoes` (agregadas por meta
antes do join). Usa o `alvo_75_percent` gravado em `dim_metas`, não a view anterior.

| Coluna | Significado |
| --- | --- |
| `id_config`, `nome_config` | Configuração da roda |
| `id_eixo`, `ordem_apresentacao`, `nome_eixo` | Eixo da roda |
| `total_metas_eixo` | Metas ligadas ao eixo |
| `alvo_total_eixo` | Soma de `alvo_75_percent` das metas do eixo |
| `execucoes_realizadas` | Check-ins das metas do eixo |
| `percentual_preenchimento` | `execucoes_realizadas / alvo_total_eixo * 100` (0 sem alvo) |

### `vw_dashboard_final` (`database/views/vw_dashboard_final.sql`)

Uma linha por meta e ano. Parte de `vw_expectativa_metas`, junta `dim_metas`,
`dim_subcategorias` e os check-ins do mesmo ano em `fact_execucoes`.

| Coluna | Significado |
| --- | --- |
| `area_vida`, `subcategoria` | Área de vida da meta |
| `titulo`, `ano` | Meta e ano |
| `total_dias_100`, `alvo_75_percent` | Vindos de `vw_expectativa_metas` |
| `total_realizado` | Check-ins da meta no ano |
| `progresso_atual` | `total_realizado / total_dias_100 * 100` |
| `status_75` | `META BATIDA` (atingiu o alvo), `ATENÇÃO` (80% do alvo ou mais) ou `ABAIXO DOS 75%` |

## 6. Testes

- `tests/unit/controllers/test_dashboard_controller.py`
- `tests/unit/views/test_dashboard_view.py`
- `tests/unit/views/test_roda_da_vida.py`

## 7. Imagens

As capturas e diagramas do projeto ficam em `docs/Assets/` (ex.: `docs/Assets/dashboard.png`).
