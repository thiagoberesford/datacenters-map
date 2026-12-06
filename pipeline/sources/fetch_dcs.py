#!/usr/bin/env python3
"""Busca o inventario de data centers do OpenStreetMap (Overpass API).

Fonte: OpenStreetMap (ODbL, (c) OpenStreetMap contributors). Tags usadas:
  telecom=data_center (4.9k+) e building=data_center (1.3k+), o tagging real
  da comunidade para data centers (verificado via taginfo).

E um INVENTARIO GERAL, nao especifico de IA e sem dados de consumo —
exatamente o caveat que o documento pede para qualquer inventario
(DataCenterMap incluido). Serve para mostrar a DISTRIBUICAO, nunca valores.

Guarde-se aparado (id, centro, nome, operador) + data da busca + atribuicao;
reexecutar a pedido (camada estatica, cadencia de commit, nao diaria).
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "data", "raw", "dcs_osm.json")

QUERY = """[out:json][timeout:300];
(
  nwr["telecom"="data_center"];
  nwr["building"="data_center"];
);
out center tags;"""

UA = "datacenters-map/1.0 (personal zero-cost static site; github.com/thiagoberesford)"


def fetch():
    url = "https://overpass-api.de/api/interpreter?" + urllib.parse.urlencode({"data": QUERY})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=320) as r:
        d = json.load(r)

    seen = set()
    out = []
    for el in d.get("elements", []):
        eid = (el["type"], el["id"])
        if eid in seen:
            continue
        seen.add(eid)
        lat = el.get("center", {}).get("lat") or el.get("lat")
        lon = el.get("center", {}).get("lon") or el.get("lon")
        if lat is None or lon is None:
            continue
        tags = el.get("tags", {})
        out.append({
            "id": f'{el["type"]}/{el["id"]}',
            "lat": round(lat, 5),
            "lon": round(lon, 5),
            "nome": tags.get("name") or tags.get("operator") or None,
            "operador": tags.get("operator") or None,
        })

    payload = {
        "buscado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fonte": "OpenStreetMap (ODbL, (c) OpenStreetMap contributors), via Overpass API",
        "tags": ["telecom=data_center", "building=data_center"],
        "caveat": "inventario geral de data centers: nao especifico de IA, sem dados de consumo",
        "total": len(out),
        "elementos": out,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    print(f"dcs: {len(out)} elementos -> {OUT}")


if __name__ == "__main__":
    sys.exit(fetch())
