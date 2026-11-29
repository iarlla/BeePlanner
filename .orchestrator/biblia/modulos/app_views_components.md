# Módulo app/views/components

5 nós (planejado 2, implementado 3)

- `app/views/components/__init__.py` (modulo, implementado) — Marca o pacote de componentes visuais das views; não contém lógica.
- `app/views/components/cartao_meta.py` (modulo, planejado) — Componente Flet reutilizável de cartão de meta.
- `app/views/components/cartao_meta.py#cartao_meta` (funcao, planejado) — Cartão com título, frequência e barra de progresso (0 a 1) da meta. · `def cartao_meta(meta: Meta, progresso: float | None = None) -> ft.Control`
- `app/views/components/roda_da_vida.py` (modulo, implementado) — Monta o componente visual da Roda da Vida em Flet, desenhando a teia e os eixos das áreas de vida em um canvas.
- `app/views/components/roda_da_vida.py#desenhar_roda_dinamica` (funcao, implementado) — Desenha a teia com 3 a 12 eixos (ValueError fora da faixa, RN1) e, se houver valores 0..1, o polígono de progresso; API atual do Flet (ft.Colors). · `def desenhar_roda_dinamica(quantidade_eixos: int, raio: float = 100, centro_x: float = 150, centro_y: float = 150, valores: list[float] | None = None) -> list`
