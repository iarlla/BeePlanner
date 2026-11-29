from datetime import date, datetime, timezone

from app.models.gravacao import gravar_marcador, ler_marcador, registrar_checkins, upsert_itens


class _CursorFalso:
    def __init__(self, respostas=None, rowcount=1):
        self.executados = []
        self._respostas = list(respostas or [])
        self.rowcount = rowcount

    def execute(self, sql, params=None):
        self.executados.append((" ".join(sql.split()), params))

    def fetchone(self):
        return self._respostas.pop(0) if self._respostas else None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _ConexaoFalsa:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


def _item(**extra):
    base = {
        "origem": "google_tasks", "id_externo": "t1", "tipo": "tarefa",
        "titulo": "Ler", "data": date(2026, 3, 10), "inicio": None, "fim": None,
        "status": "concluida",
        "concluida_em": datetime(2026, 3, 10, 12, tzinfo=timezone.utc),
    }
    base.update(extra)
    return base


def _test_upsert_itens_usa_on_conflict_sem_delete():
    cur = _CursorFalso()
    n = upsert_itens(_ConexaoFalsa(cur), [_item(), _item(id_externo="t2")])
    assert n == 2
    assert len(cur.executados) == 2
    sql, params = cur.executados[0]
    assert sql.startswith("INSERT INTO fact_itens_agenda")
    assert "ON CONFLICT (origem, id_externo) DO UPDATE" in sql
    assert "DELETE" not in sql.upper()
    assert params[:2] == ("google_tasks", "t1")
    assert params == ("google_tasks", "t1", "tarefa", "Ler", date(2026, 3, 10),
                      None, None, "concluida",
                      datetime(2026, 3, 10, 12, tzinfo=timezone.utc))


def _test_upsert_itens_vazio():
    cur = _CursorFalso()
    assert upsert_itens(_ConexaoFalsa(cur), []) == 0
    assert cur.executados == []


def _test_registrar_checkins_casa_titulo_e_insere():
    cur = _CursorFalso(respostas=[(7,)], rowcount=1)
    n = registrar_checkins(_ConexaoFalsa(cur), [_item(titulo="  ler ")])
    assert n == 1
    sel, upd, ins = cur.executados
    assert "FROM dim_metas" in sel[0]
    assert "lower(trim(titulo)) = lower(trim(%s))" in sel[0]
    assert sel[1] == ("  ler ",)
    assert upd[0].startswith("UPDATE fact_itens_agenda SET meta_id")
    assert upd[1] == (7, "google_tasks", "t1")
    assert ins[0].startswith("INSERT INTO fact_execucoes")
    assert "ON CONFLICT (meta_id, data_conclusao) DO NOTHING" in ins[0]
    assert ins[1][:2] == (7, date(2026, 3, 10))


def _test_registrar_checkins_ignora_pendentes_eventos_e_sem_meta():
    cur = _CursorFalso(respostas=[None])
    itens = [_item(status="pendente"),
             _item(origem="google_calendar", tipo="evento"),
             _item(titulo="Sem meta")]
    assert registrar_checkins(_ConexaoFalsa(cur), itens) == 0
    assert len(cur.executados) == 1
    assert "FROM dim_metas" in cur.executados[0][0]


def _test_registrar_checkins_conflito_nao_conta():
    cur = _CursorFalso(respostas=[(7,)], rowcount=0)
    assert registrar_checkins(_ConexaoFalsa(cur), [_item()]) == 0


def _test_ler_marcador_none_sem_linha():
    cur = _CursorFalso()
    assert ler_marcador(_ConexaoFalsa(cur), "lista1") is None
    sql, params = cur.executados[0]
    assert "FROM sync_google_estado" in sql
    assert params == ("lista1",)


def _test_ler_marcador_devolve_valor():
    valor = datetime(2026, 1, 1, tzinfo=timezone.utc)
    cur = _CursorFalso(respostas=[(valor,)])
    assert ler_marcador(_ConexaoFalsa(cur), "lista1") == valor


def _test_gravar_marcador_faz_upsert():
    valor = datetime(2026, 2, 1, tzinfo=timezone.utc)
    cur = _CursorFalso()
    assert gravar_marcador(_ConexaoFalsa(cur), "agenda", valor) is None
    sql, params = cur.executados[0]
    assert sql.startswith("INSERT INTO sync_google_estado")
    assert "ON CONFLICT (fonte) DO UPDATE" in sql
    assert params == ("agenda", valor)
