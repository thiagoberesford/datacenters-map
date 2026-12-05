#!/usr/bin/env python3
"""Gera as tabelas versionadas do pipeline: aliases.csv e timezones.csv.

Fontes:
- aliases: nomes de economias do CSV Microsoft AI Diffusion -> ISO 3166-1 alpha-3
  (pycountry + overrides manuais documentados para nomes do CSV e mojibake).
- timezones: zone.tab da IANA (/usr/share/zoneinfo/zone.tab, dominio publico),
  com overrides explicitos ponderados pela populacao para paises multi-fuso
  (sec. 4.5 do documento end-to-end).
"""
import csv
import json
import os
import pycountry

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MS_CSV = os.path.join(ROOT, "data", "raw", "AI_Diffusion_Q22026_Update.csv")
ALIASES_CSV = os.path.join(HERE, "aliases.csv")
TIMEZONES_CSV = os.path.join(HERE, "timezones.csv")

# Overrides manuais: nome no CSV da Microsoft -> (ISO3, nota)
ALIAS_OVERRIDES = {
    "T\u0178rkiye": ("TUR", "mojibake no CSV (byte 0x9f, cp1252) para Türkiye"),
    "Cote D'Ivoire": ("CIV", "ortografia do CSV"),
    "Congo (DRC)": ("COD", "denominacao do CSV"),
    "Congo": ("COG", "denominacao do CSV"),
    "French Guiana": ("GUF", "territorio nao soberano; sem geometria propria no Natural Earth 1:50m -> needsReview/noGeometry (nunca mapear para a Franca)"),
    "Taiwan": ("TWN", "ISO 3166-1 TWN; ausente do World Bank -> overrides manuais"),
    "South Korea": ("KOR", ""),
    "Russia": ("RUS", ""),
    "Vietnam": ("VNM", ""),
    "Laos": ("LAO", ""),
    "Syria": ("SYR", ""),
    "Iran": ("IRN", ""),
    "Moldova": ("MDA", ""),
    "Bolivia": ("BOL", ""),
    "Venezuela": ("VEN", ""),
    "Tanzania": ("TZA", ""),
    "Czech Republic": ("CZE", ""),
    "Myanmar": ("MMR", ""),
    "United States": ("USA", ""),
    "Gambia": ("GMB", ""),
    "Kyrgyzstan": ("KGZ", ""),
}

# Fuso representativo ponderado pela populacao para paises multi-fuso
# (simplificacao documentada na sec. 4.5). Os seis do documento + restantes
# paises multi-fuso presentes no CSV com mais de uma zona IANA.
TZ_OVERRIDES = {
    "USA": ("America/New_York", "exemplo do documento; faixa oriental concentra a populacao"),
    "RUS": ("Europe/Moscow", "populacao concentrada na Russia europeia"),
    "BRA": ("America/Sao_Paulo", "exemplo do documento"),
    "CAN": ("America/Toronto", "Ontario+Quebec concentram a populacao"),
    "AUS": ("Australia/Sydney", "NSW+VIC concentram a populacao"),
    "IDN": ("Asia/Jakarta", "exemplo do documento; Java/Sumatra concentram a populacao"),
    "PRT": ("Europe/Lisbon", "continente; Madeira/Acores excluidos"),
    "ESP": ("Europe/Madrid", "peninsula; Canarias excluidas"),
    "MEX": ("America/Mexico_City", "fuso oficial do centro"),
    "ECU": ("America/Guayaquil", "continente; Galapagos excluidas"),
    "CHL": ("America/Santiago", "continente"),
    "CHN": ("Asia/Shanghai", "fuso unico oficial de facto"),
    "KAZ": ("Asia/Almaty", "fuso oficial desde 2024 (UTC+5)"),
    "MNG": ("Asia/Ulaanbaatar", "populacao concentrada na capital"),
    "COD": ("Africa/Kinshasa", "oeste do pais concentra a populacao"),
    "PNG": ("Pacific/Port_Moresby", "fuso principal"),
    "DNK": ("Europe/Copenhagen", "Groenlandia excluida"),
    "NZL": ("Pacific/Auckland", "ilha principal"),
    "FRA": ("Europe/Paris", "metropole; territorios ultramarinhos excluidos"),
    "NOR": ("Europe/Oslo", ""),
    "JPN": ("Asia/Tokyo", ""),
    "MRT": ("Africa/Nouakchott", ""),
    "DEU": ("Europe/Berlin", "Busingen e enclave excluido"),
    "ARG": ("America/Argentina/Buenos_Aires", "populacao concentrada no centro"),
    "MYS": ("Asia/Kuala_Lumpur", "peninsula; Sarawak/Sabah excluidos"),
    "UKR": ("Europe/Kyiv", "fuso oficial; Crimea/Simferopol nao atribuida"),
    "UZB": ("Asia/Tashkent", "populacao concentrada na capital"),
}


def load_economies():
    with open(MS_CSV, encoding="cp1252") as f:
        return list(csv.DictReader(f))


def gen_aliases():
    rows = []
    for r in load_economies():
        name = r["Economy"]
        if name in ALIAS_OVERRIDES:
            iso3, note = ALIAS_OVERRIDES[name]
        else:
            iso3 = pycountry.countries.lookup(name).alpha_3
            note = ""
        rows.append({"economia": name, "iso3": iso3, "nota": note})
    with open(ALIASES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["economia", "iso3", "nota"])
        w.writeheader()
        w.writerows(rows)
    return rows


def load_zone_tab():
    path = "/usr/share/zoneinfo/zone.tab"
    mapping = {}
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                mapping.setdefault(parts[0], []).append(parts[2].strip())
    return mapping


def gen_timezones(aliases):
    zone_tab = load_zone_tab()
    iso2 = {c.alpha_3: c.alpha_2 for c in pycountry.countries}
    rows, problems = [], []
    for a in aliases:
        iso3 = a["iso3"]
        cc = iso2.get(iso3)
        zones = zone_tab.get(cc, [])
        if iso3 in TZ_OVERRIDES:
            tz, note = TZ_OVERRIDES[iso3]
            if zones and tz not in zones:
                problems.append((iso3, tz, zones))
            rows.append({"iso3": iso3, "timezone": tz, "nota": "override ponderado: " + note})
        elif len(zones) == 1:
            rows.append({"iso3": iso3, "timezone": zones[0], "nota": ""})
        elif len(zones) > 1:
            problems.append((iso3, "PRIMEIRA ZONA", zones))
            rows.append({"iso3": iso3, "timezone": zones[0], "nota": "multi-fuso sem override: rever"})
        else:
            problems.append((iso3, "SEM ZONA", []))
            rows.append({"iso3": iso3, "timezone": "", "nota": "sem zona IANA"})
    with open(TIMEZONES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["iso3", "timezone", "nota"])
        w.writeheader()
        w.writerows(rows)
    return rows, problems


if __name__ == "__main__":
    aliases = gen_aliases()
    print(f"aliases.csv: {len(aliases)} economias")
    tzrows, problems = gen_timezones(aliases)
    print(f"timezones.csv: {len(tzrows)} paises")
    if problems:
        print("ATENCAO (rever overrides):")
        for p in problems:
            print("  ", p)
        raise SystemExit(1)
