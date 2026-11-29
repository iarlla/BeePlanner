# Módulo demo/view

2 nós (planejado 1, implementado 1)

- `demo/view/beeplanner.js` (modulo, implementado) — Módulo JS compartilhado pelas páginas index, dashboard, metas, tarefas e roda-da-vida. Centraliza funções comuns, inclusive a data do cabeçalho com semana ISO 8601 (semanaIso), igual ao Python.
- `demo/view/beeplanner.js#semanaIso` (funcao, planejado) — Calcula ano e semana ISO 8601 de uma data local (quinta da semana define o ano), usada no cabeçalho em vez de %U. · `function semanaIso(data: Date): {ano: number, semana: number}`
