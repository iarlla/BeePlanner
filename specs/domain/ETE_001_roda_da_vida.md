# ETE_001 — Roda da Vida

Status: rascunho (F06/T01) · Tipo: domínio · Fontes: `specs/contextoIA.md` (seções Arquitetura de Dados e RN), `specs/features/mvc-sdd-ampliado.md` (F10)

## Objetivo

Definir o comportamento da Roda da Vida: o gráfico radar do dashboard que mostra as áreas da vida (eixos) do usuário, e a regra de transição (De-Para) quando o número de eixos muda, sem perda de metas.

## Modelo de dados

| Tabela | Papel |
|---|---|
| `configuracao_roda` | Predefinições da roda (ex.: Triângulo, Hexágono). Define a quantidade de eixos. |
| `dim_quadrantes` | Quadrantes da roda. Origem a confirmar (ver Pendências). |
| `dim_eixos` | Áreas da vida dinâmicas, vinculadas à `configuracao_roda`. Limite de 3 a 12 eixos. |
| `dim_metas` | Hábitos/tarefas. Usa `subcategoria_id` (área) e `eixo_id` opcional (posição na roda). |

- `dim_metas.subcategoria_id`: área da vida à qual a meta pertence.
- `dim_metas.eixo_id` (opcional): eixo da roda ao qual a meta está atribuída. Metas sem eixo não aparecem no radar.
- A validação de progresso por eixo é calculada pela View SQL `vw_radar_roda_da_vida` (ver RN3).

## Regras

- **RN1 — Roda dinâmica (3 a 12 eixos).** O radar do dashboard se adapta a qualquer quantidade de eixos entre 3 e 12, usando trigonometria no Flet (cada eixo em um ângulo igual a 360° / n). Abaixo de 3 eixos não há polígono para desenhar. Os limites de 3 e 12 valem para qualquer configuração de roda.
- **RN2 — Transição De-Para.** Ao reduzir a quantidade de eixos (ex.: de Hexágono para Triângulo), o sistema:
  1. nunca deleta metas;
  2. exige um mapeamento De-Para que realoca as metas dos eixos de origem para os eixos de destino;
  3. executa a realocação como `UPDATE dim_metas SET eixo_id = <destino> WHERE eixo_id = <origem>` dentro de uma transação `BEGIN`/`COMMIT`;
  4. em qualquer erro, executa `ROLLBACK` e mantém os eixos e as metas como estavam.
  - Nenhum `DELETE` em `dim_metas` faz parte dessa operação.
- **RN3 — Progresso.** A validação de progresso por eixo é calculada pela View SQL `vw_radar_roda_da_vida`, a partir de `fact_execucoes` (ver ETE_002 para o alvo de 75%).

## Exemplos

- **Hexágono → Triângulo.** A roda tem 6 eixos. O usuário reduz para 3. O De-Para mapeia os eixos 4, 5 e 6 para os eixos 1, 2 e 3 (ou para os destinos escolhidos). As metas com `eixo_id` 4, 5 e 6 recebem o novo `eixo_id` em uma única transação. Nenhuma linha de `dim_metas` é removida.
- **Erro durante o De-Para.** Se o `UPDATE` do terceiro eixo falhar, o `ROLLBACK` desfaz os dois anteriores. A roda continua como Hexágono.
- **Dois eixos.** A configuração com 2 eixos é inválida pela RN1. Não há polígono a desenhar.

## Pendências

- Origem e conteúdo de `dim_quadrantes`: não constam em `specs/contextoIA.md` nem em `specs/features/`. Definir antes da implementação.
- Origem do campo `dim_metas.eixo_id` e da relação com `subcategoria_id`: não constam nas fontes listadas. Confirmar com o schema da F08.

## Fontes

- `specs/contextoIA.md`: Arquitetura de Dados (`configuracao_roda`, `dim_eixos`, `dim_metas`, `fact_execucoes`) e RN1 a RN3.
- `specs/features/mvc-sdd-ampliado.md`: F06 (RN1 3–12 eixos, RN2 De-Para) e F10 (De-Para em transação SQL, sem deletar metas).
