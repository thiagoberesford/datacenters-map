#!/usr/bin/env python3
"""Construi o data pack (SSOT) a partir das fontes vendored.

Camadas:
  1. Uso por pais: AI User Share (Microsoft AI Diffusion, MIT), trimestre mais
     recente; 36 economias marcadas regionalAverage.
  2. Adocao -> requests: utilizadores = share x populacao ativa (World Bank);
     proxy de intensidade = PIB per capita PPP (fallback declarado, marcado
     intensityAssumed); normalizacao PONDERADA por utilizadores de IA
     (propriedade: soma(users x indice) = soma(users)).
  3. Perfis EcoLogits pre-calculados (leve/padrao/pesado) - pipeline/ecologits.py.
  4. Carbono lente utilizador: requests x Wh/request x fator de grid do pais
     (fatores EcoLogits/OWID; sem fator local -> needsReview). Agua NUNCA e
     atribuida ao pais do utilizador (proibido no pipeline).
  5. Curvas do motor + fuso representativo por pais.

Estados honestos: observed | regionalAverage | intensityAssumed | needsReview.
"""
import csv
import json
import os
from datetime import datetime, timezone

import ecologits
import engine
import infra_regions
import operators as operators_mod
import routing

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "data-pack.json")
GEOJSON = os.path.join(ROOT, "assets", "geo", "ne_50m_admin_0_countries.geojson")

REQUESTS_BASE = 5.0  # requests/utilizador/dia (parametro central do slider)
PROFILE_DEFAULT = "padrao"


def load_csv(path, encoding="cp1252"):
    with open(path, encoding=encoding) as f:
        return list(csv.DictReader(f))


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_json_maybe_gz(path):
    """Le .geojson ou .geojson.gz (o raw admin-1 e vendado comprimido)."""
    if path.endswith(".gz"):
        import gzip
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    return load_json(path)


def latest_wb(rows):
    """Ultimo valor nao nulo por pais (linhas ja ordenadas por ano asc)."""
    out = {}
    for r in rows:
        iso = r.get("countryiso3code")
        if not iso or r.get("value") is None:
            continue
        year = int(r["date"])
        cur = out.get(iso)
        if cur is None or year > cur[1]:
            out[iso] = (float(r["value"]), year)
    return {k: v[0] for k, v in out.items()}, {k: v[1] for k, v in out.items()}


def detect_regional_averages(rows):
    """Economias com serie identica em todos os periodos (grupo >= 2)."""
    from collections import defaultdict
    groups = defaultdict(list)
    cols = [c for c in rows[0] if c != "Economy"]
    for r in rows:
        groups[tuple(r[c] for c in cols)].append(r["Economy"])
    out = set()
    for names in groups.values():
        if len(names) >= 2:
            out.update(names)
    return out


def main():
    aliases = {r["economia"]: r["iso3"] for r in load_csv(os.path.join(HERE, "aliases.csv"), "utf-8")}
    timezones = {r["iso3"]: r["timezone"] for r in load_csv(os.path.join(HERE, "timezones.csv"), "utf-8")}
    overrides = load_csv(os.path.join(HERE, "manual_overrides.csv"), "utf-8")
    manual_pop, manual_gdp = {}, {}
    for r in overrides:
        if r["campo"] == "populacao_15_64":
            manual_pop[r["iso3"]] = float(r["valor"])
        elif r["campo"] == "pib_pc_ppp":
            manual_gdp[r["iso3"]] = float(r["valor"])

    ms_rows = load_csv(os.path.join(RAW, "AI_Diffusion_Q22026_Update.csv"))
    assert len(ms_rows) == 147, f"esperado 147 economias, tenho {len(ms_rows)}"
    assert set(r["Economy"] for r in ms_rows) == set(aliases), "aliases fora de sincronia com o CSV"

    regional = load_json(os.path.join(HERE, "regional_averages.json"))
    regional_expected = set()
    for g in regional["groups"].values():
        regional_expected.update(g["economias"])
    regional_detected = detect_regional_averages(ms_rows)
    assert regional_detected == regional_expected, (
        "lista de regionalAverage diverge da deteccao automatica: "
        f"so na lista: {regional_expected - regional_detected}; "
        f"so na deteccao: {regional_detected - regional_expected}"
    )

    period = sorted((c for c in ms_rows[0] if c != "Economy"))[-1]
    layer1 = {}
    for r in ms_rows:
        name = r["Economy"]
        share = float(r[period].rstrip("%")) / 100.0
        layer1[aliases[name]] = {
            "nome": name,
            "ai_user_share": round(share, 4),
            "periodo": period,
            "adocao": "regionalAverage" if name in regional_expected else "observed",
        }

    pop, pop_year = latest_wb(load_json(os.path.join(RAW, "wb_population_15_64.json"))[1])
    gdp, gdp_year = latest_wb(load_json(os.path.join(RAW, "wb_gdp_pc_ppp.json"))[1])
    mixes = {e["name"]: e for e in load_json(os.path.join(RAW, "ecologits_electricity_mixes.json"))["electricity_mixes"]}

    perfis = ecologits.build_profiles()

    # --- Camada 2: utilizadores, proxy, normalizacao ponderada ---
    countries = {}
    for iso3, l1 in layer1.items():
        pop_v = pop.get(iso3, manual_pop.get(iso3))
        gdp_v = gdp.get(iso3, manual_gdp.get(iso3))
        users = l1["ai_user_share"] * pop_v if pop_v else None
        countries[iso3] = {
            **l1,
            "populacao_ativa": round(pop_v, 1) if pop_v else None,
            "populacao_fonte": "override manual" if iso3 in manual_pop else "World Bank",
            "proxy_pib_pc": round(gdp_v, 1) if gdp_v else None,
            "utilizadores_ativos": round(users, 1) if users else None,
        }

    # Proxy de intensidade: PIB per capita (fallback declarado -> intensityAssumed).
    # Slot pronto para proxy de trafego per capita quando existir (v1/MVP).
    have_users = {k: v for k, v in countries.items() if v["utilizadores_ativos"]}
    have_proxy = {k: v for k, v in have_users.items() if v["proxy_pib_pc"]}
    sem_proxy = set(have_users) - set(have_proxy)
    if sem_proxy:
        print(f"AVISO: sem proxy de intensidade para {sorted(sem_proxy)} -> needsReview/noIntensityProxy")

    media_ponderada = sum(v["proxy_pib_pc"] * v["utilizadores_ativos"] for v in have_proxy.values()) \
        / sum(v["utilizadores_ativos"] for v in have_proxy.values())
    for iso3, v in have_proxy.items():
        v["_indice_raw"] = v["proxy_pib_pc"] / media_ponderada
        v["indice_intensidade"] = round(v["_indice_raw"], 6)
        v["requests_dia_base"] = round(v["utilizadores_ativos"] * REQUESTS_BASE * v["_indice_raw"], 2)
        v["intensidade_fonte"] = "pib_pc_ppp (fallback)"

    # Propriedade da normalizacao ponderada (sobre valores brutos, pre-arredondamento)
    left = sum(v["utilizadores_ativos"] * v["_indice_raw"] for v in have_proxy.values())
    right = sum(v["utilizadores_ativos"] for v in have_proxy.values())
    assert abs(left - right) / right < 1e-12, "normalizacao ponderada violada"
    for v in have_proxy.values():
        del v["_indice_raw"]

    # --- Camada 4: carbono lente utilizador; estados honestos ---
    for iso3, v in countries.items():
        state = "intensityAssumed" if v.get("intensidade_fonte") and v["adocao"] == "observed" \
            else v["adocao"]
        mix = mixes.get(iso3)
        tz = timezones.get(iso3, "")
        reasons = []
        if mix is None:
            reasons.append("noEmissionFactor")
        if iso3 not in have_proxy:
            reasons.append("noIntensityProxy")
        geo_iso = geometry_iso_set()
        if iso3 not in geo_iso:
            reasons.append("noGeometry")
        if v["utilizadores_ativos"] is None:
            reasons.append("noDenominator")
        if reasons:
            v["estado"] = "needsReview"
            v["razoes"] = reasons
        else:
            v["estado"] = state
        if mix:
            v["fator_grid_kg_co2_kwh"] = mix["gwp"]
            v["fator_grid_wue_off_site"] = mix["wue"]
        v["timezone"] = tz
        # Agua por pais do utilizador: PROIBIDA. Nada aqui e calculado a nivel
        # de utilizador; agua apenas na geografia do compute (perfis *_world e
        # overlay de infraestrutura v1).

    # CO2e dia na lente utilizador com o perfil por defeito (multiplicativo:
    # o front-end recalcula com o slider e o perfil escolhido)
    padrao_wh = perfis[PROFILE_DEFAULT]["wh_por_request"]
    for v in countries.values():
        if v["estado"] != "needsReview" and "fator_grid_kg_co2_kwh" in v:
            kwh_dia = v["requests_dia_base"] * padrao_wh / 1000.0
            v["co2e_dia_kg_padrao"] = round(kwh_dia * v["fator_grid_kg_co2_kwh"], 3)

    # --- Matriz de roteamento (v2): lente compute pais a pais ---
    region_ids = {r["id"] for r in infra_regions.REGIONS}
    geo_props = {}
    for iso3 in countries:
        f = primary_feature(iso3)
        if f is not None:
            geo_props[iso3] = {
                "continent": f["properties"].get("CONTINENT"),
                "subregion": f["properties"].get("SUBREGION"),
            }
    routes = routing.build_routing(geo_props, region_ids)
    for iso3, v in countries.items():
        if v["estado"] != "needsReview" and iso3 in routes:
            v["rota"] = routes[iso3]

    geo_out = filter_geo_for_pack(set(countries))

    # --- Inventario OSM de data centers (pontos; distribuicao, nunca valores) ---
    dcs_path = os.path.join(ROOT, "assets", "geo", "dcs.pack.geojson")
    dcs_geo = build_dcs_geojson()
    with open(dcs_path, "w", encoding="utf-8") as f:
        json.dump(dcs_geo, f, ensure_ascii=False)

    # --- Limites admin-1 e cidades (Natural Earth, dominio publico) ---
    build_boundary_packs()

    pack = {
        "meta": {
            "versao": "v7",
            "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "periodo_adocao": period,
            "fontes": {
                "adocao": "Microsoft AI Diffusion Report (MIT) - CSV AI_Diffusion_Q22026_Update.csv",
                "populacao_ativa": "World Bank SP.POP.1564.TO (ultimo ano nao nulo 2019-2024)",
                "pib_pc_ppp": "World Bank NY.GDP.PCAP.PP.CD (fallback de intensidade)",
                "fatores_grid": "EcoLogits electricity_mixes (CC BY-SA; GWP: OWID; WUE off-site: WRI)",
                "perfis": "EcoLogits (CC BY-SA): ML.ENERGY, BoaviztAPI, ADEME Lees-Perasso 2026",
                "geografia": "Natural Earth 1:50m admin-0 (dominio publico)",
                "fusos": "IANA zone.tab + overrides ponderados por populacao",
                "roteamento": "pipeline/routing.py: suposicoes documentadas (overrides + continente/subregiao NE), regioes do overlay publico",
                "infraestrutura": "pipeline/infra_regions.py: EcoLogits electricity_mixes (CC BY-SA) + inventario DataCenterMap (localizacao, sem consumo)",
                "inventario_dc": "OpenStreetMap (ODbL, (c) OpenStreetMap contributors) via Overpass; tags telecom=building=data_center; inventario geral, nao especifico de IA, sem consumo",
                "pue_wue_operadores": "pipeline/operators.py: medias de frota divulgadas pelos operadores em relatorios de sustentabilidade (AWS, Equinix, Digital Realty, Microsoft, Google, Meta, NTT, QTS, CyrusOne, Flexential, Vantage, STACK, Switch, CoreSite, Iron Mountain, atNorth, OVHcloud); valor divulgado pela empresa, nunca a medicao desta instalacao",
                "divisoes_admin": "Natural Earth 1:50m admin-1 states/provinces (dominio publico)",
                "cidades": "Natural Earth 10m populated places (dominio publico)",
            },
            "parametros": {
                "requests_por_utilizador_dia_base": REQUESTS_BASE,
                "tokens_output": ecologits.DEFAULT_OUTPUT_TOKENS,
                "perfil_default": PROFILE_DEFAULT,
                "fator_mundial_gwp_kg_co2_kwh": ecologits.WORLD_GWP_KG_PER_KWH,
                "fator_mundial_wue_off_site_l_kwh": ecologits.WORLD_WUE_OFF_SITE,
                "pue": ecologits.DEFAULT_PUE,
                "wue_on_site": ecologits.DEFAULT_WUE_ON_SITE,
            },
            "limitacoes": [
                "Camada de intensidade (proxy de trafego) em fallback PIB per capita: elo mais fraco da cadeia",
                "Fuso unico representativo ponderado pela populacao em paises multi-fuso (curva diurna)",
                "Dia acumulado partilhado: 00:00 GMT+00:00 para todos os paises (v7); as curvas seguem o relogio local, a janela e GMT",
                "Curvas diurnas assumidas, nao medidas",
                "Fatores de emissao anuais; variacao horaria real da rede nao representada",
                "PUE/WUE por operador sao medias de frota divulgadas pela empresa, nao medicoes da instalacao; operadores sem publicacao ficam sem valor",
            ],
        },
        "perfis": perfis,
        "curvas": engine.get_curves(),
        "infra_regioes": infra_regions.build_infra_regions(mixes),
        "paises": countries,
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pack, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "assets", "geo", "countries.pack.geojson"), "w", encoding="utf-8") as f:
        json.dump(geo_out, f, ensure_ascii=False)

    ok = [v for v in countries.values() if v["estado"] != "needsReview"]
    nr = {k: v["razoes"] for k, v in countries.items() if v["estado"] == "needsReview"}
    total_users = sum(v["utilizadores_ativos"] for v in ok if v.get("utilizadores_ativos"))
    total_req = sum(v["requests_dia_base"] for v in ok if v.get("requests_dia_base"))
    print(f"pack: {len(countries)} paises | ok: {len(ok)} | needsReview: {len(nr)} {nr}")
    print(f"utilizadores ativos globais: {total_users:,.0f}")
    print(f"requests/dia globais (base=5): {total_req:,.0f} (= usuarios x {total_req / total_users:.4f})")
    print(f"perfis: " + ", ".join(f"{n}={p['wh_por_request']} Wh/req" for n, p in perfis.items()))


def _rdp(points, eps):
    """Douglas-Peucker iterativo (sem recursao profunda)."""
    if len(points) < 3:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        ax, ay = points[i]
        bx, by = points[j]
        dx, dy = bx - ax, by - ay
        norm = (dx * dx + dy * dy) or 1.0
        best, bi = -1.0, -1
        for k in range(i + 1, j):
            px, py = points[k]
            t = ((px - ax) * dx + (py - ay) * dy) / norm
            # projecao no segmento; distancia perpendicular
            qx, qy = ax + t * dx, ay + t * dy
            d = (px - qx) ** 2 + (py - qy) ** 2
            if d > best:
                best, bi = d, k
        if best > eps * eps:
            keep[bi] = True
            stack.append((i, bi))
            stack.append((bi, j))
    return [p for p, k in zip(points, keep) if k]


def _simplify_ring(ring, eps):
    """Um anel simplificado: DP + arredondamento a 3 decimais (~111m)."""
    pts = [(round(x, 3), round(y, 3)) for x, y in ring]
    pts = _rdp(pts, eps)
    # anel fechado minimo de 4 pontos (triangulo + fecho)
    if len(pts) < 4:
        return None
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts


def _simplify_geom(geom, eps):
    """Polygon/MultiPolygon simplificados; anel sem pontos suficientes cai fora
    (ausencia honesta de detalhe abaixo da escala, nunca geometria quebrada)."""
    def poly(p):
        rings = [_simplify_ring(r, eps) for r in p]
        rings = [r for r in rings if r]
        return rings if rings else None

    if geom["type"] == "Polygon":
        rings = poly(geom["coordinates"])
        return {"type": "Polygon", "coordinates": rings} if rings else None
    if geom["type"] == "MultiPolygon":
        out = []
        for p in geom["coordinates"]:
            rings = poly(p)
            if rings:
                out.append(rings)
        return {"type": "MultiPolygon", "coordinates": out} if out else None
    return geom


def build_boundary_packs():
    """Versoes empacotadas: admin-1 1:10m simplificado (linhas de estado/
    provincia, eps 0.05 graus ~5km: invisivel nos zooms onde a camada vive)
    e populated places 1:10m (nome + populacao), propriedades aparadas."""
    admin_raw = os.path.join(ROOT, "data", "raw", "ne_10m_admin_1.geojson.gz")
    cities_raw = os.path.join(ROOT, "data", "raw", "ne_10m_populated_places.geojson")

    if os.path.exists(admin_raw):
        src = load_json_maybe_gz(admin_raw)
        feats = []
        for f in src["features"]:
            g = _simplify_geom(f["geometry"], 0.05)
            if g is None:
                continue
            feats.append({
                "type": "Feature",
                "properties": {"name": f["properties"].get("name")},
                "geometry": g,
            })
        out = {"type": "FeatureCollection", "features": feats}
        with open(os.path.join(ROOT, "assets", "geo", "admin1.pack.geojson"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)

    if os.path.exists(cities_raw):
        src = load_json(cities_raw)
        feats = []
        for f in src["features"]:
            pop = f["properties"].get("pop_max") or 0
            coords = f["geometry"]["coordinates"]
            if not coords or pop <= 0:
                continue
            feats.append({
                "type": "Feature",
                "properties": {"name": f["properties"].get("name"), "pop": pop},
                "geometry": {"type": "Point", "coordinates": coords},
            })
        out = {"type": "FeatureCollection", "features": feats}
        with open(os.path.join(ROOT, "assets", "geo", "cities.pack.geojson"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)


def build_dcs_geojson(raw_path=None):
    """Pontos OSM (ODbL) a partir do raw aparado; se o raw nao existe, pack sem pontos
    (a ausencia honesta e o caminho testado em test_dcs.py)."""
    if raw_path is None:
        raw_path = os.path.join(ROOT, "data", "raw", "dcs_osm.json")
    if not os.path.exists(raw_path):
        return {"type": "FeatureCollection", "features": []}
    with open(raw_path, encoding="utf-8") as f:
        raw = json.load(f)
    feats = []
    for e in raw["elementos"]:
        props = {"nome": e["nome"] or "data center", "id": e["id"]}
        if e.get("operador"):
            props["operador"] = e["operador"]
            # PUE/WUE: media de frota divulgada pelo operador (relatorio de
            # sustentabilidade), NUNCA a medicao desta instalacao; operadores
            # sem publicacao ficam sem as chaves (ausencia honesta).
            pub = operators_mod.published_props(e["operador"])
            if pub:
                props.update(pub)
        feats.append({
            "type": "Feature",
            "properties": props,
            "geometry": {"type": "Point", "coordinates": [e["lon"], e["lat"]]},
        })
    return {"type": "FeatureCollection", "features": feats}




_GEO = None


def _load_geo():
    global _GEO
    if _GEO is None:
        _GEO = load_json(GEOJSON)
    return _GEO


def _features_by_iso3():
    """Features do Natural Earth 1:50m agrupadas por ISO_A3_EH (identidade ISO)."""
    by = {}
    for f in _load_geo()["features"]:
        iso = f["properties"]["ISO_A3_EH"]
        if iso and iso != "-99":
            by.setdefault(iso, []).append(f)
    return by


def primary_feature(iso3):
    """Feature principal do pais: com duplicados (ex.: AUS + territorios
    dependentes), a principal e a que tem ADM0_A3 == ISO_A3_EH."""
    feats = _features_by_iso3().get(iso3, [])
    for f in feats:
        if f["properties"]["ADM0_A3"] == iso3:
            return f
    return feats[0] if len(feats) == 1 else None


def geometry_iso_set():
    return {iso for iso in _features_by_iso3() if primary_feature(iso) is not None}


def filter_geo_for_pack(iso3_set):
    """GeoJSON do deployment: exatamente uma feature principal por ISO3 do
    pack que TEM geometria (sem geometria -> needsReview/noGeometry, fora)."""
    feats = []
    for iso3 in sorted(iso3_set):
        f = primary_feature(iso3)
        if f is None:
            continue
        feats.append(f)
    return {"type": "FeatureCollection", "features": feats}


if __name__ == "__main__":
    main()
