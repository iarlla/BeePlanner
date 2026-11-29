# Módulo app/controllers

3 nós (implementado 3)

- `app/controllers/__init__.py` (modulo, implementado) — Marca o pacote de controllers; ainda sem lógica.
- `app/controllers/relatos_cli.py` (modulo, implementado) — Linha de comando dos relatos e do sync (python -m app.controllers.relatos_cli), para o agendador (cron / Agendador de Tarefas); nunca abre janela.
- `app/controllers/relatos_cli.py#main` (funcao, implementado) — Interpreta contrato:cli-relatos, roda o sync (salvo --sem-sync), calcula o período, consulta, monta e envia ou simula; devolve 0 ou código de erro. · `def main(argv: list[str] | None = None) -> int`
