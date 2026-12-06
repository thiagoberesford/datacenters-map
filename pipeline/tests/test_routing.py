"""Matriz de roteamento v2: regras documentadas, cobertura total dos ativos."""
import routing

REGIONS = {"irl-dublin", "nordics", "us-virginia", "us-arizona", "cn-beijing", "sea-singapore"}


def _route(iso, continent, subregion=""):
    region, rule = routing.route_for(iso, continent, subregion)
    return region, rule


def test_overrides_explicitos():
    assert _route("SWE", "Europe", "Northern Europe")[0] == "nordics"
    assert _route("ISL", "Europe", "Northern Europe")[0] == "nordics"
    assert _route("CHN", "Asia", "Eastern Asia")[0] == "cn-beijing"
    assert _route("HKG", "Asia", "Eastern Asia")[0] == "sea-singapore"


def test_regras_continente():
    assert _route("USA", "North America")[0] == "us-virginia"
    assert _route("BRA", "South America")[0] == "us-virginia"
    assert _route("DEU", "Europe")[0] == "irl-dublin"
    assert _route("NGA", "Africa")[0] == "irl-dublin"
    assert _route("JPN", "Asia", "Eastern Asia")[0] == "sea-singapore"
    assert _route("AUS", "Oceania")[0] == "sea-singapore"


def test_western_asia_sobe_para_hub_europeu():
    assert _route("TUR", "Asia", "Western Asia")[0] == "irl-dublin"
    assert _route("ARE", "Asia", "Western Asia")[0] == "irl-dublin"
    assert _route("KAZ", "Asia", "Central Asia")[0] == "irl-dublin"


def test_toda_rota_tem_nota_documentada():
    for iso, (region, rule) in [
        ("SWE", _route("SWE", "Europe", "Northern Europe")),
        ("USA", _route("USA", "North America")),
    ]:
        assert region in RULE_COPY_KEYS
        assert rule


RULE_COPY_KEYS = set(routing.RULE_COPY)


def test_build_routing_cobertura_e_ids_validos():
    countries = {
        "USA": {"continent": "North America", "subregion": "Northern America"},
        "DEU": {"continent": "Europe", "subregion": "Western Europe"},
        "SWE": {"continent": "Europe", "subregion": "Northern Europe"},
        "CHN": {"continent": "Asia", "subregion": "Eastern Asia"},
        "JPN": {"continent": "Asia", "subregion": "Eastern Asia"},
        "XXX": {"continent": "Atlantis", "subregion": ""},
    }
    out = routing.build_routing(countries, REGIONS)
    assert {k: v["regiao"] for k, v in out.items()} == {
        "USA": "us-virginia", "DEU": "irl-dublin", "SWE": "nordics",
        "CHN": "cn-beijing", "JPN": "sea-singapore",
    }
    # sem regra -> sem rota (nunca inventada)
    assert "XXX" not in out
    for v in out.values():
        assert v["regiao"] in REGIONS and v["regra"] and v["nota"]


def test_pack_todos_os_paises_ativos_roteados():
    """Contract: no pack deployado, todo o pais com estado != needsReview
    tem rota valida para uma regiao do overlay."""
    import json
    import os
    pack = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "data", "data-pack.json")))
    region_ids = {r["id"] for r in pack["infra_regioes"]}
    unrouted = [iso for iso, c in pack["paises"].items()
                if c["estado"] != "needsReview" and "rota" not in c]
    assert not unrouted, f"paises ativos sem rota: {unrouted}"
    for c in pack["paises"].values():
        if "rota" in c:
            assert c["rota"]["regiao"] in region_ids
