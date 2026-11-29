# Módulo scripts/daily_ops

2 nós (implementado 2)

- `scripts/daily_ops/seed_from_csv.py` (modulo, implementado) — Script de carga que lê metas_12_areas.csv e popula o banco SQLite local do MVP com a configuração mestre da roda da vida e as metas das 12 áreas.
- `scripts/daily_ops/seed_from_csv.py#rodar_seed` (funcao, implementado) — Executa a carga do CSV dentro de uma transação, criando primeiro a configuração 'Teia de Aranha (12 Eixos)' com 3 a 12 eixos para depois inserir as metas. · `def rodar_seed(conn=None, caminho_csv='metas_12_areas.csv') -> None`
