"""Contract test 1:1 (obrigatorio, falha o build se violado).

Cada ISO3 do data pack com geometria tem EXATAMENTE uma feature no GeoJSON
do deployment, e vice versa: nenhuma feature orfa. Paises needsReview/noGeometry
ficam de fora do GeoJSON por design (ausencia visivel, nunca mapear ao pai).
"""
import json
import os

from conftest import PACK_PATH


def test_pack_tem_147_economias(pack):
    assert len(pack["paises"]) == 147


def test_contract_1_para_1(pack, geo_deployed):
    by_iso = {}
    for f in geo_deployed["features"]:
        iso = f["properties"]["ISO_A3_EH"]
        by_iso.setdefault(iso, []).append(f)
    pack_isos = set(pack["paises"])
    com_geometria = {k for k, v in pack["paises"].items()
                     if "noGeometry" not in v.get("razoes", [])}
    # 1) cada ISO3 do pack com geometria aparece exatamente 1x
    assert set(by_iso) == com_geometria, (
        f"no pack sem geo: {com_geometria - set(by_iso)}; "
        f"no geo sem pack: {set(by_iso) - com_geometria}")
    for iso, feats in by_iso.items():
        assert len(feats) == 1, f"{iso} tem {len(feats)} geometrias no deployment"
    # 2) nenhuma feature orfa
    for f in geo_deployed["features"]:
        assert f["properties"]["ISO_A3_EH"] in pack_isos
    # 3) geometria ausente => estado honesto correspondente
    for iso in pack_isos - com_geometria:
        assert pack["paises"][iso]["estado"] == "needsReview"
        assert "noGeometry" in pack["paises"][iso]["razoes"]


def test_needs_review_nunca_tem_numeros_fabricados(pack):
    for iso, v in pack["paises"].items():
        if v["estado"] == "needsReview":
            assert "requests_dia_base" not in v, f"{iso}: needsReview com requests"
            assert "co2e_dia_kg_padrao" not in v, f"{iso}: needsReview com CO2e"


def test_estados_sao_validos(pack):
    VALID = {"observed", "regionalAverage", "intensityAssumed", "needsReview"}
    for iso, v in pack["paises"].items():
        assert v["estado"] in VALID, f"{iso}: estado {v['estado']}"
