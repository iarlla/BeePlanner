"""Janela Tkinter de envio manual dos relatos.

Permite escolher o tipo de relato e o destinatário (padrão EMAIL_DESTINATARIO),
editar o HTML pré-preenchido e enviar. No relato diário a ata é gravada em
diario_bordo antes do SMTP (enviar_com_ata); os demais só enviam (enviar_email).
Importar este módulo não abre janela: tkinter só é carregado em abrir_janela.
"""

from __future__ import annotations

from datetime import date, datetime

from app.config.configuracao import Config, carregar_config
from app.models.banco import conectar
from app.models.consulta import buscar_ata, buscar_itens
from app.models.periodo import periodo, referencia_padrao
from app.services.email_service import enviar_com_ata, enviar_email
from app.views.email.relato import assunto_relato, montar_relato

_TIPOS = ("diario", "semanal", "mensal", "anual")


def _hoje(config: Config) -> date:
    return datetime.now(config.tz_relato).date()


def _preparar(config: Config, tipo: str) -> tuple[str, str, date]:
    """Monta (html, assunto, dia de referência) do relato; no diário reaproveita a ata do dia, se houver."""
    referencia = referencia_padrao(tipo, _hoje(config))
    inicio, fim, rotulo = periodo(tipo, referencia)
    conn = conectar(config)
    try:
        if tipo == "diario":
            ata = buscar_ata(conn, inicio)
            html = ata or montar_relato(tipo, inicio, fim, rotulo, buscar_itens(conn, inicio, fim))
        else:
            html = montar_relato(tipo, inicio, fim, rotulo, buscar_itens(conn, inicio, fim))
    finally:
        conn.close()
    return html, assunto_relato(tipo, rotulo), inicio


def _enviar(config: Config, tipo: str, para: list[str], assunto: str, html: str, dia: date) -> tuple[bool, str]:
    """Diário: grava a ata (commit) e só então envia. Demais: só envia."""
    if tipo == "diario":
        conn = conectar(config)
        try:
            return enviar_com_ata(conn, config, para, assunto, html, dia)
        finally:
            conn.close()
    try:
        enviar_email(config, para, assunto, html)
    except Exception as erro:  # noqa: BLE001 - o motivo vai para a janela
        return False, f"{type(erro).__name__}: {erro}"
    return True, "enviado"


def _destinatarios(texto: str) -> list[str]:
    return [p.strip() for p in texto.split(",") if p.strip()]


def abrir_janela(config: Config | None = None) -> None:
    """Abre a janela de envio manual e bloqueia até ela ser fechada."""
    import tkinter as tk
    from tkinter import messagebox, scrolledtext

    config = config or carregar_config()
    estado: dict[str, object] = {"dia": _hoje(config)}

    janela = tk.Tk()
    janela.title("BeePlanner - Relatos")
    janela.geometry("900x700")

    topo = tk.Frame(janela, padx=10, pady=10)
    topo.pack(fill=tk.X)

    tk.Label(topo, text="Tipo de relato:").grid(row=0, column=0, sticky=tk.W, pady=5)
    tipo_var = tk.StringVar(value="diario")
    tk.OptionMenu(topo, tipo_var, *_TIPOS).grid(row=0, column=1, sticky=tk.W, pady=5)

    tk.Label(topo, text="Destinatário:").grid(row=1, column=0, sticky=tk.W, pady=5)
    entrada_para = tk.Entry(topo, width=50)
    entrada_para.grid(row=1, column=1, sticky=tk.W, pady=5)
    entrada_para.insert(0, ", ".join(config.destinatarios))

    tk.Label(topo, text="Assunto:").grid(row=2, column=0, sticky=tk.W, pady=5)
    entrada_assunto = tk.Entry(topo, width=50)
    entrada_assunto.grid(row=2, column=1, sticky=tk.W, pady=5)

    meio = tk.Frame(janela, padx=10, pady=5)
    meio.pack(fill=tk.BOTH, expand=True)
    tk.Label(meio, text="Conteúdo (HTML):").pack(anchor=tk.W)
    editor = scrolledtext.ScrolledText(meio, wrap=tk.WORD, height=20)
    editor.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def recarregar(*_args) -> None:
        tipo = tipo_var.get()
        try:
            html, assunto, dia = _preparar(config, tipo)
        except Exception as erro:  # noqa: BLE001 - mostra o erro e segue editável
            messagebox.showerror("Erro BeePlanner", f"Falha ao montar o relato: {erro}")
            return
        estado["dia"] = dia
        entrada_assunto.delete(0, tk.END)
        entrada_assunto.insert(0, assunto)
        editor.delete("1.0", tk.END)
        editor.insert(tk.END, html)

    def acao_enviar() -> None:
        para = _destinatarios(entrada_para.get())
        assunto = entrada_assunto.get().strip()
        html = editor.get("1.0", tk.END)
        if not para or not assunto or not html.strip():
            messagebox.showerror("Erro", "Por favor, preencha todos os campos.")
            return
        ok, msg = _enviar(config, tipo_var.get(), para, assunto, html, estado["dia"])
        if ok:
            messagebox.showinfo("Sucesso BeePlanner", f"Relato {msg}: {assunto}")
            janela.destroy()
        else:
            messagebox.showerror("Erro BeePlanner", msg)

    tipo_var.trace_add("write", recarregar)

    botoes = tk.Frame(janela, padx=20, pady=20)
    botoes.pack(fill=tk.X)
    tk.Button(botoes, text="Cancelar", command=janela.destroy, width=15, bg="#ffcccc").pack(side=tk.LEFT)
    tk.Button(botoes, text="ENVIAR 🐝", command=acao_enviar, width=20, bg="#ccffcc",
              font=("Arial", 10, "bold")).pack(side=tk.RIGHT)

    recarregar()
    janela.mainloop()
