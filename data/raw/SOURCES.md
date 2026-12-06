# Fontes vendored (data/raw) e licencas

Tudo o que o data pack deriva esta nesta pasta. Nenhuma fonte com restricao
de redistribuicao (ex.: Electricity Maps) e usada ou publicada.

| Ficheiro | Fonte | Licenca | Camada |
|---|---|---|---|
| `AI_Diffusion_Q22026_Update.csv` | Microsoft AI Diffusion Report (github.com/microsoft/ai-diffusion-report) | MIT | 1: AI User Share (adocao), 147 economias, trimestral |
| `wb_population_15_64.json` | World Bank API, indicador SP.POP.1564.TO (2019-2024, ultimo nao nulo) | CC BY 4.0 | 2: denominador populacao em idade ativa |
| `wb_gdp_pc_ppp.json` | World Bank API, indicador NY.GDP.PCAP.PP.CD (2010-2024, ultimo nao nulo; ERI/VEN/SSD com anos antigos, ano registado no pack) | CC BY 4.0 | 2: proxy de intensidade (fallback declarado) |
| `ecologits_electricity_mixes.json` | EcoLogits (github.com/mlco2/ecologits), `ecologits/data/electricity_mixes.json` | CC BY-SA 4.0 | 4: fatores de grid por pais (GWP kgCO2/kWh: Our World in Data; WUE off-site L/kWh: WRI; ADPe/PE: ADEME Base Empreinte) |
| `owid_world_carbon_intensity.csv` | Our World in Data (github.com/owid/energy-data, extrato das linhas World) | CC BY 4.0 | 4: fator mundial (carbon_intensity_elec, 2025: 458.290 gCO2/kWh) |
| (nao vendored) | Natural Earth 1:50m admin-0 countries (`assets/geo/ne_50m_admin_0_countries.geojson`) | Dominio publico (CC0) | geografia do coropletico |
| (nao vendored) | IANA tzdata `zone.tab` (/usr/share/zoneinfo) | Dominio publico | 5: fusos locais |
| (constantes em codigo) | EcoLogits methodology/llm_inference: ML.ENERGY (GPU energia/latencia), BoaviztAPI (servidor p5.48xlarge), ADEME Lees-Perasso et al. 2026 (GPU embodied) | CC BY-SA 4.0 | 3: perfis leve/padrao/pesado |

| `ne_10m_admin_1.geojson.gz` | Natural Earth 1:10m admin-1 states/provinces (espelho geojson nvkelso/natural-earth-vector; o 1:50m do espelho esta INCOMPLETO: 294 features, 9 paises), vendado em gzip, simplificado no build (eps 0.05) | Dominio publico (CC0) | geografia de base: estados/provincias (zoom >= 3.2) |
| `ne_10m_populated_places.geojson` | Natural Earth 1:10m populated places (simple), 7.332 lugares com populacao | Dominio publico (CC0) | geografia de base: pontos e rotulos de cidades (zoom >= 3.2/3.8) |
| `fonts/ChivoMono.ttf`, `fonts/OFL.txt` | Chivo Mono (google/fonts, variavel) - gera os glyphs PBF do mapa | OFL 1.1 | rotulos das cidades (face unica da folha) |

## Overrides manuais (pipeline/manual_overrides.csv)

- **TWN**: Taiwan nao existe no World Bank. Populacao 15-64 e PIB pc PPP de
  fontes publicas citadas (nstat.gov.tw, IMF WEO).
- **CUB**: sem serie publica aberta de PIB pc PPP (WDI/IMF/UN) -> needsReview
  com razao `noIntensityProxy` (ausencia honesta, nunca zero fabricado).
- **GUF**: French Guiana e territorio com AI User Share proprio mas sem
  geometria separada no Natural Earth (faz parte da feature da Franca) ->
  needsReview `noGeometry` (nunca mapeada ao pais pai).

## Notas de encoding

O CSV da Microsoft vem em cp1252 com um byte mojibake para "Türkiye"
(0x9f). O pipeline le cp1252 e a tabela de aliases resolve o nome literal.
