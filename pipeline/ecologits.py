"""Camada 3: impacto por request, metodo EcoLogits (LCA ISO 14044).

Porta fielmente as formulas e constantes publicadas do EcoLogits
(mlco2/ecologits, CC BY-SA 4.0; https://ecologits.ai/latest/methodology/llm_inference/),
cujas fontes sao o benchmark ML.ENERGY (GPU), BoaviztAPI/Lees-Perasso et al. 2026
(embodied) e OWID/ADEME/WRI (fatores eletricos). Nada aqui e inventado:
toda a constante vem da metodologia publicada.

Cadeia por perfil:
  E_GPU[Wh] = tokens x f_E(P_ativo, B=64)
  E_servidor = E_servidor\\GPU + n_gpu x E_GPU
  E_request = PUE x E_servidor                     (uso, inclui PUE)
  I_embodied_request = dT/(B x vida_util) x I_embodied_servidor   (alocacao por utilizacao)
  energia_request = E_request + energia_equivalente_embodied
  co2e_world = energia_request x fator_mundial
  agua_world  = E_servidor x (WUE_on_site + PUE x WUE_off_site_mundial)
"""
import math

# Constantes publicadas do EcoLogits (ecologits/impacts/llm.py)
MODEL_QUANTIZATION_BITS = 16          # Q = 16 bits
GPU_ENERGY_ALPHA = 1.1665273170451914e-06
GPU_ENERGY_BETA = -0.011205921025579175
GPU_ENERGY_GAMMA = 4.052928146734005e-05
LATENCY_ALPHA = 0.0006785088094353663
LATENCY_BETA = 0.0003119310311688259
LATENCY_GAMMA = 0.019473717579473387
GPU_MEMORY = 80.0                     # GB (H100 80GB)
GPU_EMBODIED_GWP = 273.0              # kgCO2eq por GPU (ADEME, Lees-Perasso et al. 2026)
SERVER_GPUS = 8                       # GPUs instaladas (p5.48xlarge)
SERVER_POWER_KW = 1.2                 # servidor sem GPUs (BoaviztAPI)
SERVER_EMBODIED_GWP = 5700.0          # kgCO2eq sem GPUs (BoaviztAPI)
HARDWARE_LIFESPAN_S = 3 * 365 * 24 * 60 * 60
BATCH_SIZE = 64                        # B fixado pela metodologia

# Configuracao de datacenter por omissao: OpenAI/Azure (Microsoft, EUA),
# da tabela publica da metodologia EcoLogits.
DEFAULT_PUE = 1.20
DEFAULT_WUE_ON_SITE = 0.569            # L/kWh

# Fatores mundiais (fallback documentado; fator local vem do pais quando existe)
WORLD_GWP_KG_PER_KWH = 0.458290       # OWID world carbon_intensity_elec (gCO2/kWh / 1000)
WORLD_WUE_OFF_SITE = 3.908            # L/kWh, default mundial do proprio dataset EcoLogits (WRI)

DEFAULT_OUTPUT_TOKENS = 250

# Perfis por dimensao de modelo (parametros em MILHOES DE MILHOES/bilhoes,
# como na regressao ML.ENERGY da metodologia EcoLogits: "active parameters
# (in billions)"). Escolha representativa documentada; a regressao cobre
# modelos ate 200B parametros.
#   leve   = mini/flash (classe ~8B, ex.: Llama-3.1-8B / flash)
#   padrao = mid-size (classe ~70B, ex.: Llama-3.3-70B / 4o-mini)
#   pesado = frontier/reasoning (classe ~200B)
PROFILES = {
    "leve": {"p_ativo_b": 8.0, "p_total_b": 8.0, "descricao": "modelos mini/flash (~8B)"},
    "padrao": {"p_ativo_b": 70.0, "p_total_b": 70.0, "descricao": "modelos medios (~70B)"},
    "pesado": {"p_ativo_b": 200.0, "p_total_b": 200.0, "descricao": "frontier/reasoning (~200B)"},
}


def gpu_energy_wh_per_token(p_ativo_b: float, batch: int = BATCH_SIZE) -> float:
    """f_E(P_ativo, B) em Wh por output token (P_ativo em milhoes de milhoes)."""
    return (GPU_ENERGY_ALPHA * math.exp(GPU_ENERGY_BETA * batch) * p_ativo_b
            + GPU_ENERGY_GAMMA)


def latency_per_token_s(p_ativo_b: float, batch: int = BATCH_SIZE) -> float:
    """f_L(P_ativo, B) em segundos por output token (P_ativo em milhoes de milhoes)."""
    return LATENCY_ALPHA * p_ativo_b + LATENCY_BETA * batch + LATENCY_GAMMA


def gpu_required_count(p_total_b: float, quant_bits: int = MODEL_QUANTIZATION_BITS) -> int:
    """Numero de GPUs, arredondado para cima em base 2 (metodologia EcoLogits)."""
    model_memory_gb = p_total_b * 1e9 * quant_bits / 8 / 1e9
    n = math.ceil(model_memory_gb / GPU_MEMORY)
    return 2 ** math.ceil(math.log2(n))


def compute_profile(p_ativo_b: float, p_total_b: float,
                    output_tokens: int = DEFAULT_OUTPUT_TOKENS,
                    pue: float = DEFAULT_PUE,
                    wue_on_site: float = DEFAULT_WUE_ON_SITE,
                    gwp_world: float = WORLD_GWP_KG_PER_KWH,
                    wue_off_site_world: float = WORLD_WUE_OFF_SITE) -> dict:
    """Cadeia completa EcoLogits para um perfil; devolve Wh, gCO2e e L por request."""
    n_gpu = gpu_required_count(p_total_b)
    e_gpu_wh = output_tokens * gpu_energy_wh_per_token(p_ativo_b)
    d_t_s = output_tokens * latency_per_token_s(p_ativo_b)

    # E_servidor\GPU(Wh) = dT(h) x W(kW->W) x n_gpu/8 x 1/B
    e_server_nogpu_wh = (d_t_s / 3600.0) * (SERVER_POWER_KW * 1000.0) * (n_gpu / SERVER_GPUS) / BATCH_SIZE
    e_server_wh = e_server_nogpu_wh + n_gpu * e_gpu_wh
    e_request_wh = pue * e_server_wh

    # Embodied alocado ao request: dT/(B x vida) x [(n_gpu/8) x I_server + n_gpu x I_gpu]
    embodied_server_gwp = (n_gpu / SERVER_GPUS) * SERVER_EMBODIED_GWP + n_gpu * GPU_EMBODIED_GWP
    embodied_request_gwp = d_t_s / (BATCH_SIZE * HARDWARE_LIFESPAN_S) * embodied_server_gwp
    # Energia equivalente do embodied (Wh) via fator mundial: kg / (kg/kWh) = kWh -> Wh
    embodied_request_wh = embodied_request_gwp / gwp_world * 1000.0

    energia_request_wh = e_request_wh + embodied_request_wh
    co2e_world_g = (e_request_wh / 1000.0) * gwp_world * 1000.0 + embodied_request_gwp * 1000.0
    agua_world_l = (e_server_wh / 1000.0) * (wue_on_site + pue * wue_off_site_world)

    return {
        "wh_por_request": round(energia_request_wh, 6),
        "wh_uso": round(e_request_wh, 6),
        "wh_embodied": round(embodied_request_wh, 6),
        "co2e_world_g": round(co2e_world_g, 6),
        "agua_world_l": round(agua_world_l, 6),
        "n_gpu": n_gpu,
    }


def build_profiles() -> dict:
    return {name: {**compute_profile(p["p_ativo_b"], p["p_total_b"]),
                   "descricao": p["descricao"],
                   "p_ativo_b": p["p_ativo_b"], "p_total_b": p["p_total_b"]}
            for name, p in PROFILES.items()}
