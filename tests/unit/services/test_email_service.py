from datetime import date

import pytest

from app.services import email_service
from app.config.configuracao import carregar_config
from app.services.email_service import enviar_com_ata, enviar_email, enviar_relato, salvar_ata


def _config():
    return carregar_config(
        {
            "EMAIL_ADDRESS": "eu@exemplo.com",
            "EMAIL_APP_PASSWORD": "segredo",
            "EMAIL_DESTINATARIO": "a@exemplo.com",
        }
    )


class _SmtpFalso:
    def __init__(self, registro, falhar=False):
        self.registro = registro
        self.falhar = falhar
        self.mensagens = []

    def __call__(self, host, port, *args, **kwargs):
        self.registro.append(("smtp_abrir", host, port))
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.registro.append(("smtp_fechar",))
        return False

    def login(self, usuario, senha):
        self.registro.append(("login", usuario, senha))
        if self.falhar:
            raise OSError("falha de login")

    def send_message(self, msg):
        self.registro.append(("enviar",))
        self.mensagens.append(msg)


class _CursorFalso:
    def __init__(self, registro):
        self.registro = registro

    def execute(self, sql, params=None):
        self.registro.append(("execute", " ".join(sql.split()), params))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _ConexaoFalsa:
    def __init__(self, registro):
        self.registro = registro

    def cursor(self):
        return _CursorFalso(self.registro)

    def commit(self):
        self.registro.append(("commit",))


def _test_enviar_email_usa_credenciais_e_html():
    reg = []
    smtp = _SmtpFalso(reg)
    enviar_email(_config(), ["a@x.com", "b@x.com"], "Assunto", "<p>oi</p>", smtp_factory=smtp)
    assert reg[0][0] == "smtp_abrir"
    assert ("login", "eu@exemplo.com", "segredo") in reg
    msg = smtp.mensagens[0]
    assert msg["Subject"] == "Assunto"
    assert msg["From"] == "eu@exemplo.com"
    assert "a@x.com" in msg["To"] and "b@x.com" in msg["To"]
    corpo = msg.get_body(preferencelist=("html",))
    assert "<p>oi</p>" in corpo.get_content()


def _test_enviar_email_levanta_em_falha():
    with pytest.raises(OSError):
        enviar_email(_config(), ["a@x.com"], "A", "<p/>", smtp_factory=_SmtpFalso([], falhar=True))


def _test_salvar_ata_upsert_com_dia_ano_e_semana_iso():
    reg = []
    salvar_ata(_ConexaoFalsa(reg), date(2026, 1, 1), "<p>ata</p>")
    _, sql, params = reg[0]
    assert "INSERT INTO diario_bordo" in sql
    assert "ON CONFLICT (data_diario) DO UPDATE" in sql
    # 2026-01-01: dia 1, semana ISO 1
    assert params == (date(2026, 1, 1), 1, 1, "<p>ata</p>")
    reg2 = []
    salvar_ata(_ConexaoFalsa(reg2), date(2027, 1, 1), "x")
    # 2027-01-01 cai na semana ISO 53 de 2026
    assert reg2[0][2] == (date(2027, 1, 1), 1, 53, "x")


def _test_enviar_com_ata_grava_e_comita_antes_do_smtp(monkeypatch):
    reg = []
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", _SmtpFalso(reg))
    ok, motivo = enviar_com_ata(_ConexaoFalsa(reg), _config(), ["a@x.com"], "A", "<p/>", date(2026, 3, 2))
    assert ok is True
    nomes = [r[0] for r in reg]
    assert nomes.index("execute") < nomes.index("commit") < nomes.index("smtp_abrir")
    assert "enviar" in nomes


def _test_enviar_com_ata_falha_smtp_mantem_ata(monkeypatch):
    reg = []
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", _SmtpFalso(reg, falhar=True))
    ok, motivo = enviar_com_ata(_ConexaoFalsa(reg), _config(), ["a@x.com"], "A", "<p/>", date(2026, 3, 2))
    assert ok is False
    assert "falha de login" in motivo
    nomes = [r[0] for r in reg]
    assert "commit" in nomes
    assert nomes.index("commit") < nomes.index("smtp_abrir")


def _test_enviar_relato_so_envia(monkeypatch):
    reg = []
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", _SmtpFalso(reg))
    ok, _ = enviar_relato(_config(), ["a@x.com"], "A", "<p/>")
    assert ok is True
    assert [r[0] for r in reg if r[0] in ("execute", "commit")] == []
    assert "enviar" in [r[0] for r in reg]


def _test_enviar_relato_falha_retorna_motivo(monkeypatch):
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", _SmtpFalso([], falhar=True))
    ok, motivo = enviar_relato(_config(), ["a@x.com"], "A", "<p/>")
    assert ok is False and "falha de login" in motivo


def _test_enviar_relato_nao_recebe_conexao():
    import inspect

    assert "conn" not in inspect.signature(enviar_relato).parameters
    assert "diario_bordo" not in inspect.getsource(enviar_relato)
