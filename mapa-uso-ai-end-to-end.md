# Mapa Dinâmico de Uso de IA por País com Emissões — Documento End-to-End (v2)

## 1. Visão e âmbito

Um mapa-múndi interativo onde cada país mostra o uso de IA "em tempo real" (pedidos/requests a IA generativa, animados ao vivo) e, por cima, o impacto ambiental estimado (energia, CO₂e, água) calculado com a metodologia EcoLogits. O "tempo real" segue o truque do TheAIMeters: baselines periódicas + interpolação no cliente, com transparência total sobre as suposições.

**Âmbito**: projeto pessoal. Site estático (GitHub Pages) com pipeline agendado; custo total 0€.

## 2. Princípios

1. **Ausência honesta**: países sem dados ficam marcados `needsReview`, nunca interpolados nem zerados.
2. **Um dado, uma representação**: um único data pack gerado por pipeline é a fonte; tudo o que o site mostra deriva dele.
3. **Suposições declaradas**: cada número tem a sua fórmula e fontes visíveis numa página de metodologia própria.
4. **Física antes de conveniência**: o carbono é um poluente globalmente misturado (pode ser atribuído à geografia do utilizador); a água é escassez estritamente local (só pode ser atribuída à geografia do processamento). As duas lentes e as duas métricas nunca se misturam indevidamente.
5. **Cadências separadas e explícitas**: cada camada de dados tem a sua frequência natural; nenhuma camada é atualizada mais depressa do que a sua fonte muda.

## 3. Arquitetura

```mermaid
flowchart TD
  A["Fontes trimestrais/anuais<br/>(adopção, fatores de emissão)"] --> B["Pipeline<br/>(syncs + normalização ISO + testes)"]
  C["Fontes diárias<br/>(APIs públicas: HF, GitHub, arXiv...)"] --> D["JSON diário same-origin<br/>(via deployment do Pages)"]
  E["Perfis EcoLogits<br/>(3 cenários pré-calculados)"] --> B
  B --> F["Data pack em git<br/>(SSOT, cadência lenta)"]
  D --> G["Site estático<br/>(GitHub Pages)"]
  F --> G
  G --> H["Mapa MapLibre<br/>+ motor de interpolação"]
  G --> I["Painel de metodologia"]
```

## 4. Metodologia end-to-end

### 4.1 Camada 1: uso por país (AI User Share, Microsoft AI Diffusion)

A base país a país é o AI User Share da Microsoft: a percentagem da população em idade ativa de cada economia que usou um produto de IA generativa no período. Como é calculado:

- Telemetria agregada e anonimizada dos serviços Microsoft, ajustada por quota de dispositivos/sistemas operativos, penetração de internet e população ativa (World Bank/CEIC)
- Rácio móvel-desktop por país para escalar do desktop para o total
- 147 economias, **atualização trimestral**, CSV público com licença MIT

**Caveats a propagar no data pack**:

- É adopção (usou/não usou), não intensidade (ver 4.2)
- 36 das 147 economias recebem média regional partilhada: marcar como `regionalAverage`
- É telemetria de um só ecossistema (Microsoft), com independência estatística desktop/mobile assumida como simplificação

### 4.2 Camada 2: de adopção a requests (intensidade ponderada por país)

Não existe fonte pública de volumes de requests por país, por isso esta ponte é uma camada de suposições. Mas em vez de um parâmetro global único e estático, a intensidade é **ponderada por país** com proxies públicas:

```
utilizadores_país = AI User Share × população_idade_ativa
proxy_país = tráfego per capita (World Bank ChatGPT traffic per internet user, Cloudflare Radar ou Similarweb)
média_ponderada = Σ(proxy_país × utilizadores_país) / Σ(utilizadores_país)
índice_intensidade_país = proxy_país / média_ponderada
requests_dia_país = utilizadores_país × requests_por_utilizador_dia_base × índice_intensidade_país
```

- `requests_por_utilizador_dia_base` (ex.: 5) é o parâmetro central, editável na interface (ver secção 10)
- **Normalização ponderada, não aritmética**: a média é ponderada pelos utilizadores de IA de cada país. Uma média aritmética simples entre os 147 países deixaria microestados e outliers tecnológicos distorcer a escala. Propriedade resultante: Σ_país (utilizadores_país × índice_país) = Σ_país utilizadores_país, logo o valor do slider representa rigorosamente a média global real por utilizador ativo, e o total mundial de pedidos é sempre total_utilizadores × slider
- O índice de intensidade evita assumir que um utilizador ocasional num país em desenvolvimento faz tantos pedidos diários quanto um knowledge worker num hub tecnológico
- Fallback declarado quando não há proxy de tráfego: PIB per capita (World Bank), marcado `assumption`
- Continua a ser o elo mais fraco da cadeia, e é apresentado como tal

### 4.3 Camada 3: impacto por request (EcoLogits, perfis pré-calculados)

Metodologia de referência para o custo ambiental de um request:

- LCA ISO 14044, bottom-up; unidade funcional: 1 request de inferência (treino excluído)
- Uso: energia do servidor GPU (benchmark ML.ENERGY) × PUE; embodied via BoaviztAPI, alocado por vida útil
- Request médio por defeito: 250 output tokens
- Impactos multicritério via fator elétrico; sem fator local, fator mundial (ADEME Base Empreinte)

**Perfil por dimensão de modelo (em vez de um escalar único)**: o data pack guarda, para cada camada de cenário, um objeto com três perfis pré-calculados:

```
"perfis": {
  "leve":    { "wh_por_request": ..., "co2e_world": ..., "agua_world": ... },
  "padrao":  { "wh_por_request": ..., "co2e_world": ..., "agua_world": ... },
  "pesado":  { "wh_por_request": ..., "co2e_world": ..., "agua_world": ... }
}
```

(leve = modelos mini/flash; padrão = modelos médios; pesado = frontier/reasoning). Assim o seletor de mix de modelos da v2 funciona 100% no cliente, sem recalcular fórmulas LCA no browser: escolher o mix é só interpolar entre os três perfis pré-calculados.

### 4.4 Camada 4: atribuição geográfica (métricas separadas por física, não por conveniência)

**Carbono (poluente global)**: duas lentes legítimas.

- **Lente utilizador** (por defeito): fator de emissão do país onde o pedido nasce. "Que impacto gera a população de X." Cobertura total (147 economias).
- **Lente compute**: atribui o carbono à geografia do processamento. Exige uma **matriz de roteamento** (país de origem → região de data center que serve o pedido). Sem essa matriz, pintar países de utilizadores com fatores de compute seria uma suposição não documentada, portanto a lente compute é desenhada como **overlay de infraestrutura** (ver abaixo), não como coroplético país a país.

**Água (escassez local)**: o consumo de água (arrefecimento + geração elétrica) acontece exclusivamente no local de processamento. Usar o WUE do país do utilizador é fisicamente enganador e **está proibido no pipeline**. A água é sempre calculada e mostrada na geografia do compute:

```
água = eletricidade_região_DC × (WUE_região_DC + intensidade_água_geração_da_região)
```

**Overlay de infraestrutura (lente compute)**: as regiões de data center com dados públicos (Irlanda, Nórdicos, Virgínia, Arizona, China, Sudese Asiático, via IEA/arXiv 2611.19080/Nature Sustainability) aparecem como círculos/bolhas sobre o mapa, com eletricidade, CO₂e e água locais. Para as coordenadas e a cobertura de operadores por país usa-se o inventário do DataCenterMap (13.686 instalações, 185 países), com o caveat declarado de que é um inventário geral de data centers (colocation/cloud/connectivity), não específico de IA e sem dados de consumo: serve para localizar e dimensionar o overlay, não para o alimentar com valores. Uma matriz de roteamento (ex.: utilizadores europeus → Frankfurt/Dublin/Suécia, a partir de divulgações de operadores e da distribuição de capacidade visível no DataCenterMap) é um deliverable da v2, com suposições documentadas; até lá, a ligação utilizador → data center não é desenhada.

### 4.5 Camada 5: motor de "tempo real" (matemática corrigida)

O servidor atualiza baselines periodicamente; o cliente anima entre elas. **Correção dimensional**: o acumulado às hh:mm:ss é a integral da curva diurna até ao instante, não o total diário multiplicado por um peso:

```
# pesos horários w(h), normalizados: Σ_{h=0..23} w(h) = 1   (fração do total diário na hora h)
# duas curvas: w_semana (seg-sex) e w_fim_de_semana (sáb-dom)   # uso corporativo/escolar cai ao fim de semana
# dia = 24h a partir da meia-noite LOCAL do país

acumulado(t) = baseline_dia × [ Σ_{h < H} w(h)  +  w(H) × (segundos_decorridos_na_hora / 3600) ]
```

onde `H` é a hora local atual do país. O contador é **recalculado a partir do relógio em cada frame** (não incremental `valor += taxa`): é idempotente, não acumula drift e sobrevive a tabs suspensas. O dia rola à meia-noite local de cada país.

**Rollover e fusos (UX e física):**

- **Tooltip obrigatório**: o acumulado por país é rotulado "Hoje (desde as 00:00 locais)". Sem isso, um visitante que veja a Europa às 00:01 WET verá os números europeus a cair a pique enquanto a América ainda está no pico da tarde, e parecerá um bug quando um país resetar a meio da sessão.
- **Contador global do cabeçalho** (soma de todos os países): como cada país rola à sua meia-noite local, nunca chega a zero, o que é realista.
- **Países multi-fuso** (EUA, Rússia, Brasil, Canadá, Austrália, Indonésia): o data pack guarda um único fuso representativo ponderado pela população (ex.: America/New_York para os EUA, America/Sao_Paulo para o Brasil), simplificação documentada na secção de metodologia, em vez de partir a geometria em fatias por fuso.

### 4.6 Estados honestos (ausência visível, nunca zeros fabricados)

| Estado | Significado |
|---|---|
| `observed` | Valor nacional observado no CSV da Microsoft |
| `regionalAverage` | Média regional partilhada (36 economias) |
| `intensityAssumed` | Intensidade derivada de fallback (PIB per capita) |
| `needsReview` | Sem fator de emissão local ou sem geometria no mapa |
| `routed` (v2) | Pedido atribuído a uma região de compute via matriz de roteamento documentada |

## 5. Fórmulas completas do pipeline

**Uso (por país, por dia):**

```
utilizadores_país = AI User Share × população_idade_ativa
requests_dia_país = utilizadores_país × requests_base × índice_intensidade_país
```

**Impacto por request (EcoLogits, três perfis):**

```
energia_request[perfil] = GPU_Wh_por_token[perfil] × tokens (250 default) × PUE + embodied_Wh[perfil]
```

**Carbono (globalmente misturado, duas lentes):**

```
CO2e_lente_utilizador = eletricidade_país_dia × fator_grid_país_utilizador
CO2e_lente_compute     = eletricidade_região_DC × fator_grid_região_DC
```

**Água (sempre compute; nunca país do utilizador):**

```
água = eletricidade_região_DC × (WUE_região_DC + intensidade_água_geração_da_região)
```

**Motor de tempo real (integral corrigida):**

```
acumulado(t) = baseline_dia × [ Σ_{h < H} w(h) + w(H) × (segundos_na_hora / 3600) ]
curvas: w_semana, w_fim_de_semana   # Σ 24h = 1 em cada
```

**Fórmulas de referência TheAIMeters (validação cruzada das estimativas globais):**

```
AI electricity ≈ (IT load × utilization × hours) × PUE
AI water ≈ (DC water per kWh × AI electricity) + (power gen water intensity × AI electricity)
AI CO₂e ≈ AI electricity × grid emission factor
GPU-hours ≈ Σ (devices × utilization × hours)
```

## 6. Normalização geográfica (passo obrigatório do pipeline)

Ponto clássico de falha em coropléticos: o CSV da Microsoft usa nomes de economias (incluindo territórios como Hong Kong, Taiwan, Porto Rico); o Natural Earth agrupa ou omite microestados e territórios disputados.

1. **Tabela de aliases versionada no repo**: cada economia do CSV → ISO 3166-1 alpha-3
2. **Regras explícitas para territórios não soberanos**: mostrar só se existir geometria no Natural Earth; senão `needsReview` com razão `noGeometry` (nunca mapear para o país "pai")
3. **Contract test que falha o build**: cada ISO3 do data pack tem exatamente uma geometria correspondente no GeoJSON, e vice versa

## 7. Cadências de atualização (alinhadas à frequência de cada fonte)

| Camada | Frequência da fonte | Mecanismo |
|---|---|---|
| Uso por país (Microsoft) | Trimestral | Commit no repo, acionado no release da Microsoft |
| Fatores de emissão abertos (Ember/IEA/JRC) | Anual | Commit anual |
| Perfis EcoLogits | Por update do EcoLogits | Commit |
| Contadores globais (HF, GitHub, arXiv, etc.) | Diária | **JSON servido same-origin pelo Pages**: ficheiro incluído no deployment (`/data/daily.json`) ou numa branch `data-daily` dedicada com commit `--amend` + force-push diário (histórico de 1 commit para sempre); sem commits no main |
| Motor de tempo real | Por frame | Relógio do browser; nada no servidor |

**Por que same-origin (Pages) em vez de assets de Release**: os assets de uma Release redirecionam para `objects.githubusercontent.com`, que pode impor restrições de CORS e rate limits quando chamado diretamente por browsers num site estático. Servir o JSON pelo próprio domínio `github.io` (ficheiro no deployment, ou branch `data-daily` com `--amend` + force-push, que mantém o histórico com um único commit) elimina o problema de CORS, ganha a cache CDN nativa do GitHub e mantém o histórico do código limpo, tudo grátis.

**Electricity Maps sai do pipeline publicado**: o Free Tier não permite armazenar/redistribuir os dados num repo público, e um cron diário não captura variação horária de qualquer forma. Os fatores horários ficam para validação pessoal local, nunca no data pack do site público. O site publica apenas fatores abertos (Ember, IEA, JRC, ADEME).

## 8. Catálogo de fontes

### 8.1 Uso/adopção e intensidade por país

| Fonte | O que dá | Cobertura | Licença/atualização |
|---|---|---|---|
| [Microsoft AI Diffusion Report](https://github.com/microsoft/ai-diffusion-report) | AI User Share | 147 economias | MIT, trimestral |
| [Our World in Data](https://ourworldindata.org/grapher/estimated-share-people-generative-ai) | Mesmo indicador, exportável | 147 economias | Gratuito |
| World Bank (ChatGPT traffic per internet user) | Proxy de intensidade per capita | Global (parcial) | Público |
| Cloudflare Radar / Similarweb | Proxy de tráfego relativo por país | Global (parcial) | API pública / parcial |
| World Bank (PIB per capita, população ativa) | Intensidade fallback + denominadores | Global | Público |
| Stanford HAI AI Index 2026 | Vibrancy multidimensional | 36 países | Anual |
| Google AI & Economy ATLAS / Anthropic Economic Index | Uso por setor/ocupação | Parcial | Relatórios |

### 8.2 Sinais globais diários (fontes do TheAIMeters)

Hugging Face Hub API, GitHub REST API, arXiv cs.AI, Stack Exchange API, OpenAI models endpoint + status, Adzuna jobs API, npms.io, MCP GitHub org. Alimentam os contadores globais do cabeçalho, via JSON diário same-origin (ver secção 7).

### 8.3 Ambiental: geografia do compute

| Fonte | O que dá | Cobertura |
|---|---|---|
| [IEA Energy and AI Observatory](https://www.iea.org/data-and-statistics/data-tools/energy-and-ai-observatory) | Eletricidade de data centers por região | Regional (CC BY 4.0) |
| de Vries (Joule 2023); de Vries-Gao (2026) | Frameworks bottom-up, carbono e água | Global |
| Li et al., Making AI Less Thirsty | Água por inferência/treino | Global |
| [arXiv:2611.19080](https://arxiv.org/abs/2611.19080) — Xie, Bistline, Xu & Suh, "AI climate trajectories shaped by growth, power choices and decarbonization" (Nov 2026, verificado) | Eletricidade AI por país + fatores locais (eGRID, JRC), com mapas | ~País |
| Nature Sustainability (US hyperscale); Scientific Data (China) | Instalações com coordenadas e atributos | EUA / China |
| [DataCenterMap](https://www.datacentermap.com/datacenters/) | Inventário de 13.686 data centers em 185 países: localizações, operadores, colocation/cloud/connectivity | Global (inventário; sem dados de consumo e não específico de IA) |

### 8.4 Metodologia e fatores de impacto

| Fonte | O que dá | Notas |
|---|---|---|
| [EcoLogits](https://ecologits.ai/latest/methodology/llm_inference/) | Energia e impactos por request (uso + embodied, PUE) | LCA ISO 14044, perfis por dimensão de modelo |
| [BoaviztAPI](https://doc.api.boavizta.org/) | Impactos embodied de servidores | API open source |
| ML.ENERGY Leaderboard (U. Michigan) | Energia medida por modelo em produção | Base do EcoLogits atual |
| Ember Climate / IEA EF / JRC / eGRID+Cambium | Fatores de emissão anuais e por região | **Fatores publicados no site** |
| ADEME Base Empreinte | Fator mundial multicritério (default) | Público |
| Electricity Maps (Free Personal Tier) | Fatores horários | **Só validação local; nunca no repo/site públicos** (restrição de redistribuição) |

## 9. Stack (tudo gratuito)

| Camada | Ferramenta |
|---|---|
| Pipeline | Node ou Python: syncs + normalização ISO + testes de contrato |
| SSOT (camadas lentas) | JSON data pack versionado em git (commits trimestrais/anuais) |
| SSOT (camada diária) | JSON same-origin via deployment do Pages ou branch `data-daily` (amend + force-push) |
| Refresh | GitHub Actions: workflow trimestral/anual (commit) + diário (deployment do Pages) |
| Mapa | MapLibre GL JS, GeoJSON Natural Earth (1:110m ou 1:50m) |
| Frontend | HTML/JS simples ou React; deploy em GitHub Pages |
| Metodologia | Página estática com fórmulas e fontes, estilo TheAIMeters |

**Custos**: 0€ obrigatórios (pipeline open source, CSV Microsoft MIT, IEA CC BY 4.0 com atribuição, APIs públicas com rate limits ok, Natural Earth domínio público, MapLibre BSD, Pages e Actions grátis em repo público, fatores Ember/IEA públicos). Opcional: domínio próprio (~10€/ano); o `github.io` chega. Coroplético puro sobre GeoJSON evita tile servers.

## 10. UX e produto

- **Slider de sensibilidade "E se..."**: controlo deslizante de 2 a 20 requests/utilizador/dia que recalcula os números do mapa instantaneamente (toda a cadeia é multiplicativa, portanto é barato). Transforma o elo mais fraco do modelo numa funcionalidade central: educa sobre a incerteza e aumenta o tempo no site.
- **Hachura diagonal para `regionalAverage`**: padrão de stripes sobre a cor base (via `fill-pattern` no MapLibre, com um pequeno PNG de padrão gerado no build). Convenção cartográfica padrão que comunica à primeira vista que o dado é estimativa regional, não medição nacional. `needsReview` fica sem cor, com tooltip explicativo.
- **Nota técnica (MapLibre)**: `fill-pattern` substitui `fill-color` dentro da mesma camada, portanto a hachura tem de ser uma **segunda camada `fill` sobreposta** à camada de cor base, com um PNG de fundo transparente (apenas as linhas diagonais semitransparentes). Registar isto para evitar surpresas na implementação do mapa.
- **Overlay de infraestrutura**: as regiões de compute com dados públicos aparecem como círculos dimensionados pela eletricidade, com CO₂e e água locais no painel; separado visualmente do coroplético de adoção.
- **Painel por país**: AI User Share, utilizadores estimados, requests/dia (com o valor atual do slider), carbono na lente ativa, estado (`observed`/`regionalAverage`/`intensityAssumed`/`needsReview`), e os contadores diários rotulados "Hoje (desde as 00:00 locais)".

## 11. Fases

- **F0 (fim de semana 1)**: CSV Microsoft + tabela de aliases ISO 3166-1 alpha-3 + fatores abertos + EcoLogits; validar a cadeia utilizadores → requests → CO₂e para 5 países; prototipar a integral do motor (curvas semana/fim de semana) numa folha de cálculo.
- **MVP**: coroplético estático (AI User Share) com hachura nos `regionalAverage`, contadores globais diários via JSON same-origin (ver secção 7), painel de metodologia.
- **v1**: motor de tempo real (integral corrigida, curvas duplas, recálculo por relógio), slider de sensibilidade, painel por país ao passar o rato, e **overlay de infraestrutura** (10-15 círculos estáticos das principais regiões de data centers, com eletricidade, CO₂e e água locais da IEA/arXiv): simples de desenhar no MapLibre e garante que a métrica da água e o Princípio 4 já estão vivos e visíveis antes da matriz de roteamento.
- **v2**: matriz de roteamento documentada (país → região de DC, a partir de divulgações de operadores), expandindo o overlay da v1 para uma lente compute país a país; seletor de mix de modelos com os três perfis pré-calculados (leve/padrão/pesado), indicadores de incerteza completos.

## 12. Design visual (regras obrigatórias)

- Fundo de mapa claro/branco com texto escuro; se houver painéis escuros, texto sempre claro e de tamanho suficiente.
- Nunca texto escuro sobre fundo escuro, nem rótulos colidentes ou sobrepostos.
- Contadores com monospace e separadores legíveis; legendas do mapa com contraste alto (a hachura deve manter contraste com a cor base, não a destruir).
- Verificação visual completa antes de cada publicação (contraste, sobreposições, legibilidade, integridade).

## 13. Limitações a declarar no site

- "Tempo real" é interpolação de baselines com uma curva diurna assumida, não medição.
- O AI User Share mede adopção, não intensidade; toda a camada de intensidade é modelada (proxies de tráfego + slider declarado) e é o elo mais fraco da cadeia.
- A lente compute é um overlay de regiões com dados públicos; sem matriz de roteamento, não há ligação utilizador → data center.
- A água é sempre reportada na geografia do compute; nunca no país do utilizador.
- A telemetria de adopção vem de um só ecossistema (Microsoft); 36 economias são médias regionais (hachuradas no mapa).
- Fatores de emissão publicados são anuais e abertos; variação horária real da rede elétrica não está representada.
- Países com múltiplos fusos horários usam um único fuso representativo ponderado pela população (simplificação documentada); o acumulado por país é sempre "desde as 00:00 locais".
- Números são indicativos para discussão, não medições auditadas, exatamente como o TheAIMeters assume.
