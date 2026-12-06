"""Matriz de roteamento v2: pais de origem -> regiao de compute.

Deliverable da v2 (documento §4.4/§11): "uma matriz de roteamento
(ex.: utilizadores europeus -> Frankfurt/Dublin/Suécia, a partir de
divulgacoes de operadores e da distribuicao de capacidade visivel no
DataCenterMap), com suposicoes documentadas".

E UMA CAMADA DE SUPOSICOES DECLARADA, nao uma medição:
- as regioes sao as seis do overlay com dados publicos (infra_regions.py);
- cada pais e roteado para a regiao DECLARADA mais proxima nesse conjunto,
  por regras de continente/subregiao do Natural Earth + overrides explicitos;
- nenhum operador publica roteamento real pais-a-pais; as regioes publicas
  conhecidas (Azure OpenAI: East US/Virgínia, Suecia, Suica, UK, França,
  West Europe; operadores em Dublin/Ashburn/Singapore) suportam a geografia
  das regras, nao a atribuicao exata por pais.

Com a matriz, a lente compute passa a ser calculavel pais a pais:
  CO2e_compute = eletricidade_regiao_DC x fator_grid_regiao_DC
  agua         = eletricidade_regiao_DC x (WUE_regiao + geracao_regiao)
(uso apenas; embodied pertence a geografia de fabrico e fica fora da
lente compute, por fisica e por honestidade.)
"""
import os

# Overrides explicitos antes das regras de continente/subregiao.
# Toda a linha e uma suposicao documentada, verificavel contra divulgacoes
# publicas de operadores (regioes publicadas) e o inventario DataCenterMap.
COUNTRY_OVERRIDES = {
    # Nordicos domesticos: operadores com presenca nordica documentada
    "SWE": "nordics", "FIN": "nordics", "DNK": "nordics", "NOR": "nordics",
    "ISL": "nordics",
    # China continental: ecossistema domestico serve local
    "CHN": "cn-beijing",
    # Hong Kong/Macao: fornecedores globais servem de hubs asiaticos
    "HKG": "sea-singapore", "MAC": "sea-singapore",
}

# Regras por subregiao (mais fino que continente; Western/Central Asia
# seguem para o hub europeu, o resto da Asia para Singapore).
SUBREGION_RULES = {
    "Western Asia": "irl-dublin",
    "Central Asia": "irl-dublin",
}

CONTINENT_RULES = {
    "Europe": "irl-dublin",
    "Africa": "irl-dublin",
    "North America": "us-virginia",
    "South America": "us-virginia",
    "Asia": "sea-singapore",
    "Oceania": "sea-singapore",
    "Antarctica": "irl-dublin",  # irrelevante na pratica; regra total
}

RULE_COPY = {
    "irl-dublin": "European/EMEA hub (operator disclosures: West Europe, UK, France, Switzerland, Sweden; doc example: European users -> Dublin)",
    "nordics": "Nordic domestic region",
    "us-virginia": "US East hub (operator disclosures: East US/Virginia; nearest declared region for the Americas)",
    "cn-beijing": "domestic Chinese ecosystem",
    "sea-singapore": "APAC hub (nearest declared region; operators publish Singapore/Tokyo hubs)",
}


def route_for(iso3, continent, subregion):
    """Regiao + id da regra que a atribuiu; None se sem rota."""
    if iso3 in COUNTRY_OVERRIDES:
        return COUNTRY_OVERRIDES[iso3], "override"
    if subregion in SUBREGION_RULES:
        return SUBREGION_RULES[subregion], f"subregion:{subregion}"
    if continent in CONTINENT_RULES:
        return CONTINENT_RULES[continent], f"continent:{continent}"
    return None, "noRule"


def build_routing(countries_props, region_ids):
    """countries_props: {iso3: {"continent":..., "subregion":...}}.
    Devolve {iso3: {"regiao": id, "regra": regra, "nota": copy}}."""
    out = {}
    for iso3, p in countries_props.items():
        region, rule = route_for(iso3, p.get("continent"), p.get("subregion"))
        if region is None or region not in region_ids:
            continue  # sem rota: o pais fica sem lente compute (honesto)
        out[iso3] = {
            "regiao": region,
            "regra": rule,
            "nota": RULE_COPY[region],
        }
    return out
