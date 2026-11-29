# Módulo app/views

3 nós (planejado 2, implementado 1)

- `app/views/__init__.py` (modulo, implementado) — Marca o pacote de views do app; não contém lógica.
- `app/views/janela_relato.py` (modulo, planejado) — Janela Tkinter de envio manual: escolha do tipo de relato e do destinatário, edição do HTML e envio com ata.
- `app/views/janela_relato.py#abrir_janela` (funcao, planejado) — Abre a janela com tipo de relato e destinatário (padrão EMAIL_DESTINATARIO), pré-preenche o HTML do relato e envia via enviar_com_ata (diário) ou enviar_email. · `def abrir_janela(config: Config | None = None) -> None`
