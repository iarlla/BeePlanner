# Módulo app/controllers

11 nós (implementado 11)

- `app/controllers/__init__.py` (modulo, implementado) — Marca o pacote de controllers; ainda sem lógica.
- `app/controllers/calendario_controller.py` (modulo, implementado) — Controller do calendário: dias do mês com itens da agenda e check-ins.
- `app/controllers/calendario_controller.py#CalendarioController` (funcao, implementado) — mes(ano, mes) devolve os dias do mês (dim_calendario) com itens de fact_itens_agenda e check-ins de cada dia. · `class CalendarioController`
- `app/controllers/dashboard_controller.py` (modulo, implementado) — Controller do dashboard: progresso anual por eixo para a roda da vida.
- `app/controllers/dashboard_controller.py#DashboardController` (funcao, implementado) — resumo(ano) devolve 3 a 12 eixos com percentual = check-ins / alvo_75_percent (limitado a 100) e totais do ano. · `class DashboardController`
- `app/controllers/meta_controller.py` (modulo, implementado) — Controller das metas para a UI Flet: lista, salva e reatribui eixos sem SQL próprio.
- `app/controllers/meta_controller.py#MetaController` (funcao, implementado) — Recebe uma fábrica de conexão; listar() devolve metas com frequência e subcategoria, salvar(meta) grava com commit/rollback, trocar_eixos(mapa) chama aplicar_de_para. · `class MetaController`
- `app/controllers/relatos_cli.py` (modulo, implementado) — Linha de comando dos relatos e do sync (python -m app.controllers.relatos_cli), para o agendador (cron / Agendador de Tarefas); nunca abre janela.
- `app/controllers/relatos_cli.py#main` (funcao, implementado) — Interpreta contrato:cli-relatos, roda o sync (salvo --sem-sync), calcula o período, consulta, monta e envia ou simula; devolve 0 ou código de erro. · `def main(argv: list[str] | None = None) -> int`
- `app/controllers/sync_controller.py` (modulo, implementado) — Controller do botão de sync na UI.
- `app/controllers/sync_controller.py#SyncController` (funcao, implementado) — sincronizar_agora() abre conexão, obtém serviços e roda o sync; devolve (ok, mensagem com contagens) sem levantar exceção para a view. · `class SyncController`
