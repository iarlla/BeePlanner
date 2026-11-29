# Módulo scripts/daily_ops

2 nós (implementado 2)

- `scripts/daily_ops/seed_from_csv.py` (modulo, implementado) — Script de carga que lê metas_12_areas.csv e popula o PostgreSQL (dim_subcategorias/dim_metas com subcategoria_id), com conexão pelo .env.
- `scripts/daily_ops/seed_from_csv.py#rodar_seed` (funcao, implementado) — Executa a carga do CSV numa transação no Postgres: resolve a subcategoria de cada área e insere as metas em dim_metas.subcategoria_id; rollback em erro. · `def rodar_seed(conn=None, caminho_csv='metas_12_areas.csv') -> None`
