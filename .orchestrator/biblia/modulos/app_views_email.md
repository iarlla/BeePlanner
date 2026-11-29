# Módulo app/views/email

7 nós (implementado 7)

- `app/views/email/__init__.py` (modulo, implementado) — Marca o pacote de templates de e-mail das views; não contém lógica.
- `app/views/email/relato.py` (modulo, implementado) — Monta o HTML dos quatro tipos de relato (diário, semanal, mensal e anual) no estilo do e-mail atual, com funções puras para cabeçalho, resumo, itens e rotina.
- `app/views/email/relato.py#agrupar_itens` (funcao, implementado) — Agrupa os itens do relato por dia (diário e semanal) ou por semana ISO (mensal e anual), em ordem cronológica, para formar as seções do e-mail. · `def agrupar_itens(tipo: str, itens: list[Item]) -> list[tuple[str, list[Item]]]`
- `app/views/email/relato.py#assunto_relato` (funcao, implementado) — Gera o assunto do e-mail do relato com o tipo e o rótulo do período, como 'BeePlanner · Relato semanal 2026-W48'. · `def assunto_relato(tipo: str, rotulo: str) -> str`
- `app/views/email/relato.py#blocos_rotina` (funcao, implementado) — Gera o HTML dos blocos de rotina por período (manhã, tarde e noite) do e-mail diário, com o espaço reservado para a ata. · `def blocos_rotina() -> str`
- `app/views/email/relato.py#montar_relato` (funcao, implementado) — Gera o HTML completo do relato, com cabeçalho, período, resumo por status e itens agrupados; no diário inclui também a rotina e a ata. · `def montar_relato(tipo: str, inicio: date, fim: date, rotulo: str, itens: list[Item], ata_html: str | None = None) -> str`
- `app/views/email/relato.py#resumo_status` (funcao, implementado) — Conta os itens por status (pendente, concluída e cancelada), sempre com as três chaves, para o bloco de resumo do relato. · `def resumo_status(itens: list[Item]) -> dict[str, int]`
