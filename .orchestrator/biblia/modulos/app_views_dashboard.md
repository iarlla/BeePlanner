# Módulo app/views/dashboard

3 nós (planejado 3)

- `app/views/dashboard/__init__.py` (modulo, planejado) — Pacote da view de dashboard em Flet.
- `app/views/dashboard/dashboard_view.py` (modulo, planejado) — View Flet do dashboard (mobile-first) a partir de prototypes/: roda da vida, totais e botão de sync.
- `app/views/dashboard/dashboard_view.py#construir_dashboard` (funcao, planejado) — Monta a coluna do dashboard com a roda (desenhar_roda_dinamica) e cartões de progresso por eixo. · `def construir_dashboard(controller: DashboardController, sync: SyncController | None = None) -> ft.Control`
