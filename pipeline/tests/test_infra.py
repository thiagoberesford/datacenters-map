"""Overlay de infraestrutura: regioes DC com fatores abertos, zero invencao."""
import math

import infra_regions

REQUIRED = ["id", "nome", "lat", "lon", "gwp_kg_co2_kwh", "wue_on_site_l_kwh",
            "agua_geracao_l_kwh", "agua_total_l_kwh", "notas", "fontes"]


def test_regioes_do_documento():
    ids = {r["id"] for r in infra_regions.build_infra_regions()}
    assert ids == {"irl-dublin", "nordics", "us-virginia", "us-arizona",
                   "cn-beijing", "sea-singapore"}


def test_campos_obrigatorios_e_valores_saos():
    for r in infra_regions.build_infra_regions():
        for k in REQUIRED:
            assert r.get(k) is not None, (r["id"], k)
        assert -90 <= r["lat"] <= 90 and -180 <= r["lon"] <= 180, r["id"]
        assert r["gwp_kg_co2_kwh"] > 0 and r["agua_total_l_kwh"] > 0, r["id"]


def test_agua_e_a_soma_on_site_mais_geracao():
    """agua_total = WUE_on_site + intensidade_geracao (formula do documento)."""
    for r in infra_regions.build_infra_regions():
        expected = r["wue_on_site_l_kwh"] + r["agua_geracao_l_kwh"]
        assert math.isclose(r["agua_total_l_kwh"], expected, abs_tol=1e-3), r["id"]


def test_nordicos_sao_media_das_quatro_mixes():
    mixes = {
        "SWE": {"gwp": 0.03526, "wue": 6.0315},
        "FIN": {"gwp": 0.05747, "wue": 4.5289},
        "DNK": {"gwp": 0.11441, "wue": 3.1935},
        "NOR": {"gwp": 0.02811, "wue": 6.6633},
        "IRL": {"gwp": 0.25654, "wue": 1.4769},
        "USA": {"gwp": 0.3844, "wue": 3.1321},
        "CHN": {"gwp": 0.52534, "wue": 6.0065},
        "SGP": {"gwp": 0.49709, "wue": 3.908},
    }
    r = {x["id"]: x for x in infra_regions.build_infra_regions(mixes)}["nordics"]
    gwp = sum(m["gwp"] for m in [mixes[k] for k in ("SWE", "FIN", "DNK", "NOR")]) / 4
    assert math.isclose(r["gwp_kg_co2_kwh"], gwp, abs_tol=1e-4)


def test_state_factor_assumed_declarado():
    regions = {r["id"]: r for r in infra_regions.build_infra_regions()}
    for rid in ("us-virginia", "us-arizona"):
        assert any("stateFactorAssumed" in n for n in regions[rid]["notas"]), rid


def test_sem_campo_de_consumo():
    """DataCenterMap e inventario sem consumo: nenhum campo de consumo existe."""
    for r in infra_regions.build_infra_regions():
        assert not any("consum" in k for k in r), r["id"]
        assert r["fontes"][1].startswith("DataCenterMap"), r["id"]
