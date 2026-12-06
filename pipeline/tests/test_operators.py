"""PUE/WUE por operador: valores publicados, nunca fabricados, nunca zerados."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw", "dcs_osm.json")
GEO = os.path.join(ROOT, "assets", "geo", "dcs.pack.geojson")


def _mod():
    import operators
    return operators


def test_todos_os_valores_sao_validos_e_tem_fonte():
    ops = _mod().OPERATORS
    assert len(ops) >= 10
    for nome, d in ops.items():
        assert d["pue"] is None or 1.0 <= d["pue"] <= 3.0, nome
        assert d["wue_l_kwh"] is None or d["wue_l_kwh"] >= 0, nome
        assert d["tipo"] and d["fonte"], nome
        if d["pue"] is None:
            assert d["pue_ano"] is None, nome  # ano so existe com valor
        if d["wue_l_kwh"] is None:
            assert d["wue_ano"] is None, nome


def test_published_props_ausencia_honesta():
    published_props = _mod().published_props
    # sem operador / operador sem publicacao -> None, nunca objeto vazio fabricado
    assert published_props(None) is None
    assert published_props("Operador Que Nao Publica") is None
    # WUE nula nao gera chave (Google nao publica WUE de frota)
    g = published_props("Google")
    assert g["op_pue"] == 1.09 and "op_wue" not in g
    # publicado: valor + ano + tipo + fonte
    a = published_props("Amazon Web Services")
    assert a["op_pue"] == 1.14 and a["op_pue_ano"] == 2025
    assert a["op_wue"] == 0.12 and a["op_wue_ano"] == 2025
    assert a["op_tipo"] == "fleet average" and a["op_fonte"]


def test_pack_une_operador_sozinho_quando_existe():
    if not os.path.exists(RAW):
        return
    import json
    geo = json.load(open(GEO))
    raw = json.load(open(RAW))
    by_id = {f["properties"]["id"]: f["properties"] for f in geo["features"]}
    ops = _mod().OPERATORS
    com_pub = 0
    com_op_sem_pub = 0
    for e in raw["elementos"]:
        props = by_id[e["id"]]
        if not e.get("operador"):
            assert "operador" not in props and "op_pue" not in props, e["id"]
            continue
        assert props["operador"] == e["operador"], e["id"]
        if e["operador"] in ops:
            com_pub += 1
            assert props["op_pue"] == ops[e["operador"]]["pue"], e["id"]
            assert props["op_tipo"] and props["op_fonte"], e["id"]
        else:
            com_op_sem_pub += 1
            assert "op_pue" not in props and "op_tipo" not in props, e["id"]
    assert com_pub > 100, "esperada cobertura substancial de operadores publicados"
    assert com_op_sem_pub > 0, "operadores sem publicacao devem existir sem valores"


def test_pack_unico_ponto_tem_ambos():
    """Ponto AWS conhecido no pack: operador + PUE + WUE com anos."""
    if not os.path.exists(RAW):
        return
    import json
    geo = json.load(open(GEO))
    aws = [f for f in geo["features"]
           if f["properties"].get("operador") == "Amazon Web Services"]
    assert aws, "esperado pelo menos um ponto AWS no inventario"
    p = aws[0]["properties"]
    assert p["op_pue"] == 1.14 and p["op_pue_ano"] == 2025
    assert p["op_wue"] == 0.12 and p["op_wue_ano"] == 2025
