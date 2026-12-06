"""Inventario OSM de data centers: pontos validos, atribuicao, zero valores."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw", "dcs_osm.json")
GEO = os.path.join(ROOT, "assets", "geo", "dcs.pack.geojson")


def test_raw_tem_atribuicao_e_caveat():
    if not os.path.exists(RAW):
        return  # sem raw: o pack navega sem pontos (testado abaixo)
    raw = json.load(open(RAW))
    assert "OpenStreetMap" in raw["fonte"] and "ODbL" in raw["fonte"]
    assert "consumo" in raw["caveat"] and "IA" in raw["caveat"]
    assert raw["total"] > 1000, f"esperado inventario substancial, tenho {raw['total']}"


def test_raw_coords_validas_e_sem_valores_de_consumo():
    if not os.path.exists(RAW):
        return
    raw = json.load(open(RAW))
    for e in raw["elementos"]:
        assert -90 <= e["lat"] <= 90 and -180 <= e["lon"] <= 180, e["id"]
        # inventario: nenhuma chave de consumo pode existir
        assert not any("consum" in k for k in e), e["id"]


def test_geojson_espelha_o_raw():
    if not os.path.exists(RAW):
        return
    raw = json.load(open(RAW))
    geo = json.load(open(GEO))
    assert geo["type"] == "FeatureCollection"
    assert len(geo["features"]) == raw["total"]
    for f, e in zip(geo["features"], raw["elementos"]):
        assert f["geometry"]["coordinates"] == [e["lon"], e["lat"]]
        assert f["properties"]["nome"]  # todo ponto tem rotulo (nome ou fallback)


def test_ausencia_de_raw_e_honesta_nao_fabricada():
    """Sem raw: pack sem pontos, nunca inventados (ausencia honesta, pinada)."""
    import build_pack
    out = build_pack.build_dcs_geojson(raw_path="/caminho/que/nao/existe/dcs_osm.json")
    assert out == {"type": "FeatureCollection", "features": []}
