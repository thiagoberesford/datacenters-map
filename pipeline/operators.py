#!/usr/bin/env python3
"""PUE/WUE publicados por operador (medias de frota divulgadas pela empresa).

Regra de honestidade: sao valores DIVULGADOS PELO OPERADOR (relatorios de
sustentabilidade), medias de frota ou valores de desenho - NUNCA a medicao
desta instalacao. Operadores sem publicacao ficam ausentes, nunca zerados.
A ausencia honesta e o estado por defeito; nenhuma chave e inventada.

Chaves = nomes canonical do inventario OSM (campo operador).
Fontes verificadas em relatorios oficiais (ver fontes em methodology).
"""
import os

import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# nome OSM -> dados publicados pelo operador
OPERATORS = {
    "Amazon Web Services": {
        "pue": 1.14, "pue_ano": 2025, "wue_l_kwh": 0.12, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "Amazon Sustainability - AWS Cloud",
    },
    "Equinix": {
        "pue": 1.39, "pue_ano": 2024, "wue_l_kwh": 0.95, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "Equinix 2024 Sustainability Data Summary",
    },
    "Digital Realty": {
        "pue": 1.38, "pue_ano": 2025, "wue_l_kwh": 0.59, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "Digital Realty 2025 Impact Report",
    },
    "Microsoft": {
        "pue": 1.17, "pue_ano": 2025, "wue_l_kwh": 0.27, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "Microsoft Datacenters - efficiency (FY25)",
    },
    "Google": {
        "pue": 1.09, "pue_ano": 2025, "wue_l_kwh": None, "wue_ano": None,
        "tipo": "fleet average",
        "fonte": "Google data center efficiency (TTM 2025)",
    },
    "Meta": {
        "pue": 1.08, "pue_ano": 2024, "wue_l_kwh": 0.19, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "Meta 2025 Environmental Data Index",
    },
    "NTT": {
        "pue": 1.35, "pue_ano": 2025, "wue_l_kwh": 0.72, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "NTT Global Data Centers Sustainability Report",
    },
    "Quality Technology Services": {
        "pue": 1.38, "pue_ano": 2025, "wue_l_kwh": 0.44, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "QTS 2025 Sustainability Report",
    },
    "CyrusOne": {
        "pue": 1.46, "pue_ano": 2025, "wue_l_kwh": 0.25, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "CyrusOne 2026 Sustainability Report",
    },
    "Flexential": {
        "pue": 1.4, "pue_ano": 2025, "wue_l_kwh": 0.0, "wue_ano": 2025,
        "tipo": "design value",
        "fonte": "Flexential 2025 ESG report (novas builds)",
    },
    "Vantage Data Centers": {
        "pue": 1.26, "pue_ano": 2023, "wue_l_kwh": None, "wue_ano": None,
        "tipo": "fleet average",
        "fonte": "Vantage 2023 ESG Report",
    },
    "Stack Infrastructure": {
        "pue": 1.3, "pue_ano": 2024, "wue_l_kwh": 1.32, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "STACK 2025 Impact Report",
    },
    "Switch": {
        "pue": 1.18, "pue_ano": None, "wue_l_kwh": None, "wue_ano": None,
        "tipo": "per-site audited",
        "fonte": "Switch - SUPERNAP Las Vegas",
    },
    "CoreSite": {
        "pue": 1.39, "pue_ano": 2021, "wue_l_kwh": None, "wue_ano": None,
        "tipo": "fleet average",
        "fonte": "CoreSite 2021 sustainability",
    },
    "Iron Mountain": {
        "pue": 1.41, "pue_ano": 2025, "wue_l_kwh": 0.82, "wue_ano": 2025,
        "tipo": "fleet average",
        "fonte": "Iron Mountain DC 2025 Sustainability Report",
    },
    "atNorth": {
        "pue": 1.21, "pue_ano": 2025, "wue_l_kwh": 0.1, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "atNorth Sustainability Report 2025",
    },
    "OVHcloud": {
        "pue": 1.26, "pue_ano": 2024, "wue_l_kwh": 0.37, "wue_ano": 2024,
        "tipo": "fleet average",
        "fonte": "OVHcloud 2024 Universal Registration Document",
    },
}


def published_props(operador):
    """Propriedades publicadas para um operador OSM; None se nao publicou nada.

    So devolve chaves com valor; WUE nula nunca aparece como 0 fabricado
    (ausencia honesta: a chave simplesmente nao existe).
    """
    if not operador:
        return None
    d = OPERATORS.get(operador)
    if d is None:
        return None
    props = {"op_tipo": d["tipo"], "op_fonte": d["fonte"]}
    if d.get("pue") is not None:
        props["op_pue"] = d["pue"]
        if d.get("pue_ano") is not None:
            props["op_pue_ano"] = d["pue_ano"]
    if d.get("wue_l_kwh") is not None:
        props["op_wue"] = d["wue_l_kwh"]
        if d.get("wue_ano") is not None:
            props["op_wue_ano"] = d["wue_ano"]
    return props


def operator_counts(raw_path=None):
    """Contagem por operador no inventario (para o painel de metodologia)."""
    if raw_path is None:
        raw_path = os.path.join(ROOT, "data", "raw", "dcs_osm.json")
    if not os.path.exists(raw_path):
        return {}
    with open(raw_path, encoding="utf-8") as f:
        raw = json.load(f)
    counts = {}
    for e in raw["elementos"]:
        op = e.get("operador")
        if op:
            counts[op] = counts.get(op, 0) + 1
    return counts
