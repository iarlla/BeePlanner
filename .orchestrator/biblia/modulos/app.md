# Módulo app

4 nós (implementado 4)

- `app/__init__.py` (modulo, implementado) — Marca o pacote raiz do app dos relatos; não contém lógica.
- `app/main.py` (modulo, implementado) — Entrypoint Flet do BeePlanner (python -m app.main): navegação entre dashboard, metas e relato.
- `app/main.py#executar` (funcao, implementado) — Chama ft.app(target=main); usado sob __main__. · `def executar() -> None`
- `app/main.py#main` (funcao, implementado) — Configura a página (título, tema, mobile-first) e a navegação entre dashboard, metas e relato, criando os controllers. · `def main(page: ft.Page) -> None`
