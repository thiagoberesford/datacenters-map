"""Overlay de infraestrutura v1: regioes de datacenter com dados publicos.

Regioes nomeadas pelo documento (Irlanda, Nordicos, Virginia, Arizona, China,
SE Asia). Fatores locais derivam do MESMO dataset EcoLogits (CC BY-SA) ja
vendored no pack (mix por pais): gwp = kg CO2e/kWh, wue off-site = L/kWh (WRI).
Nordicos = media simples das mixes SE/FI/DK/NO (composicao declarada).
Virgina e Arizona usam a mix dos EUA: nao existe fator estadual aberto no
dataset, logo o fator e nacional e a regiao e marcada `stateFactorAssumed`.

ONDE NAO HA DADO PUBLICO, NADA E FABRICADO:
- consumo eletrico por regiao: inexistente (DataCenterMap e inventario geral,
  sem consumo) -> os circulos nao mostram consumo e o raio e uniforme;
- WUE on-site por regiao: usa o default publicado do EcoLogits/Azure
  (0.569 L/kWh), marcado como default e nao como medicao regional;
- SGP: a propria mix indica fallback mundial do WUE off-site (warning
  electricity-mix-wue-world), preservado em `notas`.

Agua e SEMPRE na geografia do compute (formula do documento):
  agua_L_por_kWh = WUE_on_site + intensidade_agua_geracao (off-site)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MIXES = os.path.join(ROOT, "data", "raw", "ecologits_electricity_mixes.json")

WUE_ON_SITE_DEFAULT = 0.569  # EcoLogits/Azure, L/kWh (default, not regional)

# id, nome, mix(es) representativa(s), lat, lon, notas (EN: visitor-facing)
REGIONS = [
    {
        "id": "irl-dublin",
        "nome": "Ireland (Dublin)",
        "mixes": ["IRL"],
        "lat": 53.35, "lon": -6.26,
        "notas": ["largest European hyperscaler cluster"],
    },
    {
        "id": "nordics",
        "nome": "Nordics (SE/FI/DK/NO)",
        "mixes": ["SWE", "FIN", "DNK", "NOR"],
        "lat": 59.33, "lon": 18.07,
        "notas": ["simple average of the four country mixes"],
    },
    {
        "id": "us-virginia",
        "nome": "Virginia (Ashburn)",
        "mixes": ["USA"],
        "lat": 39.04, "lon": -77.49,
        "notas": ["stateFactorAssumed: US national factor"],
    },
    {
        "id": "us-arizona",
        "nome": "Arizona (Phoenix)",
        "mixes": ["USA"],
        "lat": 33.45, "lon": -112.07,
        "notas": ["stateFactorAssumed: US national factor", "dry climate: on-site is typically above the default; no public per-region figure"],
    },
    {
        "id": "cn-beijing",
        "nome": "China (Beijing/Tianjin)",
        "mixes": ["CHN"],
        "lat": 39.90, "lon": 116.40,
        "notas": [],
    },
    {
        "id": "sea-singapore",
        "nome": "SE Asia (Singapore)",
        "mixes": ["SGP"],
        "lat": 1.35, "lon": 103.82,
        "notas": ["off-site WUE at world fallback (warning from the mix itself)"],
    },
]


def _load_mixes():
    with open(MIXES, encoding="utf-8") as f:
        return {m["name"]: m for m in json.load(f)["electricity_mixes"]}


def build_infra_regions(mixes=None):
    """Regioes com gwp, agua por kWh e fontes; nada de consumo."""
    if mixes is None:
        mixes = _load_mixes()
    out = []
    for r in REGIONS:
        ms = [mixes[m] for m in r["mixes"]]
        gwp = sum(m["gwp"] for m in ms) / len(ms)
        wue_off = sum(m["wue"] for m in ms) / len(ms)
        water_total = WUE_ON_SITE_DEFAULT + wue_off
        notas = list(r["notas"])
        for m in ms:
            w = m.get("warnings")
            if w:
                notas.append(f"{m['name']}: {','.join(w)}")
        out.append({
            "id": r["id"],
            "nome": r["nome"],
            "lat": r["lat"],
            "lon": r["lon"],
            "mixes": r["mixes"],
            "gwp_kg_co2_kwh": round(gwp, 5),
            "wue_on_site_l_kwh": WUE_ON_SITE_DEFAULT,
            "wue_on_site_fonte": "EcoLogits/Azure default, not a regional measurement",
            "agua_geracao_l_kwh": round(wue_off, 4),
            "agua_total_l_kwh": round(water_total, 4),
            "notas": notas,
            "fontes": [
                "EcoLogits electricity_mixes (CC BY-SA; GWP: OWID; WUE off-site: WRI)",
                "DataCenterMap: inventario geral de localizacao, sem dados de consumo",
            ],
        })
    return out
