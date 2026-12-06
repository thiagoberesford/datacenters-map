#!/usr/bin/env python3
"""Busca os limites administrativos e cidades do Natural Earth (dominio publico).

admin-1 (estados/provincias) 1:10m + populated places 1:10m, do espelho
geojson do repositorio oficial nvkelso/natural-earth-vector. Nota: o espelho
geojson do 1:50m admin-1 esta INCOMPLETO (294 features, 9 paises); o 1:10m e o
completo (4.596 features, 251 paises) e e simplificado no build do pack, nao
aqui. Camada estatica, cadencia de commit; nada muda mais rapido que a fonte.
"""
import gzip
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")

BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
# (remoto, local, comprimir) - admin-1 1:10m tem 39MB: vendado em gzip (~10MB)
# para o repo nao inchar; o build le .geojson.gz diretamente.
FILES = [
    ("ne_10m_admin_1_states_provinces.geojson", "ne_10m_admin_1.geojson.gz", True),
    ("ne_10m_populated_places_simple.geojson", "ne_10m_populated_places.geojson", False),
]
UA = "datacenters-map/1.0 (personal zero-cost static site; github.com/thiagoberesford)"


def fetch():
    os.makedirs(RAW, exist_ok=True)
    for remote, local, gz in FILES:
        req = urllib.request.Request(BASE + remote, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
        path = os.path.join(RAW, local)
        if gz:
            with gzip.open(path, "wb") as f:
                f.write(data)
        else:
            with open(path, "wb") as f:
                f.write(data)
        print(f"ok: {local} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(fetch())
