# Módulo tests/models

4 nós (implementado 4)

- `tests/models/test_consulta.py` (modulo, implementado) — Testa as consultas de itens e da ata com cursor falso, sem banco real.
- `tests/models/test_datas.py` (modulo, implementado) — Testa as funções de data ISO, como a virada de ano e o rótulo da semana 53.
- `tests/models/test_gravacao.py` (modulo, implementado) — Testa a gravação de itens, check-ins e marcadores, e a leitura de marcadores, com cursor falso.
- `tests/models/test_periodo.py` (modulo, implementado) — Testa o cálculo dos períodos dos relatos e a data de referência, incluindo a virada de ano nas semanas ISO.
