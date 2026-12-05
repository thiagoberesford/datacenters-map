# AI Pulse Map (datacenters-map)

Mapa-mundial de uso de IA por pais com impacto ambiental estimado. Site
estatico, custo 0 EUR, GitHub Pages. Este repo esta na fase **F0**: pipeline
de dados e motor validados; o frontend (MapLibre) vem no MVP.

## Estrutura

```
mapa-uso-ai-end-to-end.md   documento metodologico (fonte de verdade das formulas)
data/
  raw/                       fontes vendored (ver data/raw/SOURCES.md)
  data-pack.json             SSOT gerado pelo pipeline
assets/geo/                  Natural Earth 1:50m + GeoJSON filtrado do deployment
pipeline/
  gen_tables.py              gera aliases.csv (147 economias -> ISO3) e timezones.csv
  aliases.csv                tabela de aliases versionada
  timezones.csv              fuso representativo por pais (ponderado pela populacao)
  regional_averages.json     as 36 economias com media regional (validado por deteccao)
  manual_overrides.csv       overrides documentados (TWN, CUB, GUF)
  ecologits.py               Camada 3: perfis EcoLogits (leve/padrao/pesado)
  engine.py                  Camada 5: integral da curva diurna (curvas duplas)
  build_pack.py              Camadas 1, 2 e 4 -> data/data-pack.json
  engine_prototype.py        demonstracao F0 do motor
  tests/                     pytest: contract 1:1, normalizacao ponderada, cadeia 5 paises, motor
```

## Correr

```bash
python3 pipeline/gen_tables.py      # regenera aliases + timezones
python3 pipeline/build_pack.py      # reconstrui o data pack
python3 pipeline/engine_prototype.py  # demonstracao do motor
cd pipeline/tests && python3 -m pytest -q
```

Requisitos: Python 3.11+, `pycountry`, `pytest` (sem pandas).

## O que o F0 valida

- Camada 1: AI User Share (Microsoft, MIT) das 147 economias, trimestre mais
  recente; 36 `regionalAverage` confirmadas por deteccao de serie identica.
- Camada 2: utilizadores = share x populacao ativa; normalizacao PONDERADA por
  utilizadores com a propriedade soma(users x indice) = soma(users); o total
  mundial e sempre utilizadores x slider (5 por defeito). Proxy de
  intensidade em fallback PIB per capita (marcado `intensityAssumed`).
- Camada 3: perfis EcoLogits pre-calculados (Wh, gCO2e, L de agua por request),
  constantes publicadas, PUE/embodied incluidos.
- Camada 4: carbono na lente utilizador (fator de grid do pais, fontes abertas);
  agua PROIBIDA ao nivel do pais do utilizador; sem fator ou sem geometria ->
  `needsReview` com razao.
- Camada 5: integral da curva diurna com curvas separadas semana/fim-de-semana,
  recalculada do relogio (idempotente, sem drift), rollover a meia-noite local.
- Contract test: pack e GeoJSON de deployment correspondem 1:1.

## Limitacoes F0 (declaradas)

- A camada de intensidade usa o fallback PIB per capita para todos os paises;
  o proxy de trafego per capita (World Bank/Cloudflare Radar/Similarweb) ainda
  nao foi integrado. E o elo mais fraco e e apresentado como tal.
- Curvas diurnas assumidas (documentadas no pack), nao medidas.
- Fatores de emissao anuais por pais; sem variacao horaria real da rede.
