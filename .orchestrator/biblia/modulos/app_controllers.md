# Módulo app/controllers

15 nós (implementado 15)

- `app/controllers/__init__.py` (modulo, implementado) — Marca o pacote de controllers; ainda sem lógica.
- `app/controllers/calendario_controller.py` (modulo, implementado) — Controller do calendário: dias do mês com itens da agenda e check-ins.
- `app/controllers/calendario_controller.py#CalendarioController` (funcao, implementado) — mes(ano, mes) devolve os dias do mês (dim_calendario) com itens de fact_itens_agenda e check-ins de cada dia. · `class CalendarioController`
- `app/controllers/dashboard_controller.py` (modulo, implementado) — Controller do dashboard: progresso anual por eixo para a roda da vida.
- `app/controllers/dashboard_controller.py#DashboardController` (funcao, implementado) — resumo(ano) devolve 3 a 12 eixos com percentual = check-ins / alvo_75_percent (limitado a 100) e totais do ano. · `class DashboardController`
- `app/controllers/meta_controller.py` (modulo, implementado) — Controller das metas para a UI Flet: lista, salva e reatribui eixos sem SQL próprio.
- `app/controllers/meta_controller.py#MetaController` (funcao, implementado) — Recebe uma fábrica de conexão; listar() devolve metas com frequência e subcategoria, salvar(meta) grava com commit/rollback, trocar_eixos(mapa) chama aplicar_de_para. · `class MetaController`
- `app/controllers/metas_cli.py` (modulo, implementado) — Linha de comando das metas (python -m app.controllers.metas_cli): calcula os dias-alvo a partir dos CSVs e importa o CSV de metas no banco; substitui scripts/python/calc_metas_2026.py e scripts/daily_ops/seed_from_csv.py.
- `app/controllers/metas_cli.py#calcular_metas` (funcao, implementado) — Lê os CSVs de metas e de calendário, delega a calcular_dias_alvo e grava o resultado em caminho_saida (sem nome fixo); devolve o nº de metas. Mesmo comportamento caracterizado de calculate_targets. · `def calcular_metas( caminho_metas: str | Path, caminho_calendario: str | Path, ano: int, caminho_saida: str | Path, ) -> int`
- `app/controllers/metas_cli.py#importar_csv` (funcao, implementado) — Lê o CSV com ler_csv_metas e grava com importar_metas (transação com rollback e relança); sem conn, abre via carregar_config + conectar e fecha no fim; devolve o nº de metas. · `def importar_csv(caminho_csv: str | Path, conn=None, config: Config | None = None) -> int`
- `app/controllers/metas_cli.py#main` (funcao, implementado) — Interpreta contrato:cli-metas (subcomandos calcular e importar com argparse), chama calcular_metas ou importar_csv e devolve 0, ou != 0 com mensagem em stderr em falha. · `def main(argv: list[str] | None = None) -> int`
- `app/controllers/relatos_cli.py` (modulo, implementado) — Linha de comando dos relatos e do sync (python -m app.controllers.relatos_cli), para o agendador (cron / Agendador de Tarefas); nunca abre janela.
- `app/controllers/relatos_cli.py#main` (funcao, implementado) — Interpreta contrato:cli-relatos, roda o sync (salvo --sem-sync), calcula o período, consulta, monta e envia ou simula; devolve 0 ou código de erro. · `def main(argv: list[str] | None = None) -> int`
- `app/controllers/sync_controller.py` (modulo, implementado) — Controller do botão de sync na UI.
- `app/controllers/sync_controller.py#SyncController` (funcao, implementado) — sincronizar_agora() abre conexão, obtém serviços e roda o sync; devolve (ok, mensagem com contagens) sem levantar exceção para a view. · `class SyncController`
