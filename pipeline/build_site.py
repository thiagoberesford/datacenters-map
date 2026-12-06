#!/usr/bin/env python3
"""Monta o bundle do site em _site/ (usado localmente e pelo GitHub Actions).

_site/ = site/* + data/data-pack.json + data/daily.json + geojson do deployment.
Gera site/hatch.png (padrao diagonal, fundo transparente, linhas semitransparentes
sobre a cor base -- exigencia do documento: fill-pattern numa SEGUNDA camada).
"""
import json
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "_site")


def write_hatch_png(path, size=32, period=8, thickness=2, rgba=(16, 24, 32, 150)):
    """PNG RGBA com linhas diagonais semitransparentes e fundo transparente."""
    px = bytearray()
    for y in range(size):
        px += b"\x00"  # filter none
        for x in range(size):
            # diagonal 45graus: (x + y) mod period < thickness
            if (x + y) % period < thickness:
                px += bytes(rgba)
            else:
                px += b"\x00\x00\x00\x00"
    raw = zlib.compress(bytes(px), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", raw) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    hatch = os.path.join(SITE, "hatch.png")
    write_hatch_png(hatch)

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(SITE, OUT, dirs_exist_ok=True)

    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets", "geo"), exist_ok=True)
    for src, dst in [
        ("data/data-pack.json", "data/data-pack.json"),
        ("data/daily.json", "data/daily.json"),
        ("assets/geo/countries.pack.geojson", "assets/geo/countries.pack.geojson"),
        ("assets/geo/dcs.pack.geojson", "assets/geo/dcs.pack.geojson"),
        ("assets/geo/admin1.pack.geojson", "assets/geo/admin1.pack.geojson"),
        ("assets/geo/cities.pack.geojson", "assets/geo/cities.pack.geojson"),
    ]:
        s = os.path.join(ROOT, src)
        if os.path.exists(s):
            shutil.copy2(s, os.path.join(OUT, dst))
        else:
            print(f"AVISO: {src} em falta", file=sys.stderr)
    print("_site/ montado:", len(os.listdir(OUT)), "entradas")


if __name__ == "__main__":
    main()
