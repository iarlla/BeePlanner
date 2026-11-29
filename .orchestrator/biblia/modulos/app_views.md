# Módulo app/views

4 nós (planejado 1, implementado 3)

- `app/views/__init__.py` (modulo, implementado) — Marca o pacote de views do app; não contém lógica.
- `app/views/janela_relato.py` (modulo, implementado) — View Flet de envio manual dos relatos (substitui a janela Tkinter na F10): tipo, destinatário, HTML e envio com ata no diário.
- `app/views/janela_relato.py#abrir_janela` (funcao, implementado) — Abre a view de relato numa janela Flet própria (ft.app com construir_relato); sem Tkinter. · `def abrir_janela(config: Config | None = None) -> None`
- `app/views/janela_relato.py#construir_relato` (funcao, planejado) — View Flet de envio manual: tipo, destinatário, HTML editável e envio (diário com enviar_com_ata). · `def construir_relato(config: Config) -> ft.Control`
