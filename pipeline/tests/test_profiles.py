"""Camada 3: trava a porta do metodo EcoLogits com constantes recalculadas.

Se as constantes publicadas mudarem (ou alguem as alterar por engano),
este teste falha (tolerancia 1e-6 absoluto: arredondamento do pack, nao drift).
"""
import math

import ecologits


def test_constantes_ecologits():
    assert ecologits.GPU_ENERGY_ALPHA == 1.1665273170451914e-06
    assert ecologits.GPU_ENERGY_BETA == -0.011205921025579175
    assert ecologits.GPU_ENERGY_GAMMA == 4.052928146734005e-05
    assert ecologits.BATCH_SIZE == 64
    assert ecologits.SERVER_GPUS == 8
    assert ecologits.SERVER_POWER_KW == 1.2
    assert ecologits.GPU_EMBODIED_GWP == 273.0
    assert ecologits.SERVER_EMBODIED_GWP == 5700.0
    assert ecologits.HARDWARE_LIFESPAN_S == 3 * 365 * 24 * 60 * 60
    assert ecologits.DEFAULT_OUTPUT_TOKENS == 250
    assert ecologits.DEFAULT_PUE == 1.20
    assert ecologits.DEFAULT_WUE_ON_SITE == 0.569


def _cadeia(P, tokens=250, B=64):
    """Cadeia EcoLogits completa, recalculada de forma independente."""
    n_gpu = 2 ** math.ceil(math.log2(math.ceil(P * 1e9 * 16 / 8 / 1e9 / 80)))
    wh_tok = ecologits.GPU_ENERGY_ALPHA * math.exp(ecologits.GPU_ENERGY_BETA * B) * P + ecologits.GPU_ENERGY_GAMMA
    e_gpu = tokens * wh_tok
    dt = tokens * (ecologits.LATENCY_ALPHA * P + ecologits.LATENCY_BETA * B + ecologits.LATENCY_GAMMA)
    e_server = (dt / 3600) * 1200 * (n_gpu / 8) / B + n_gpu * e_gpu
    e_request = ecologits.DEFAULT_PUE * e_server
    embodied = dt / (B * ecologits.HARDWARE_LIFESPAN_S) * ((n_gpu / 8) * 5700 + n_gpu * 273)
    embodied_wh = embodied / ecologits.WORLD_GWP_KG_PER_KWH * 1000
    agua = (e_server / 1000) * (ecologits.DEFAULT_WUE_ON_SITE
                                + ecologits.DEFAULT_PUE * ecologits.WORLD_WUE_OFF_SITE)
    return n_gpu, e_request + embodied_wh, agua


def test_perfis_recaculados_a_mao():
    for nome, p in ecologits.PROFILES.items():
        got = ecologits.compute_profile(p["p_ativo_b"], p["p_total_b"])
        n_gpu, wh, agua = _cadeia(p["p_ativo_b"])
        assert got["n_gpu"] == n_gpu
        assert abs(got["wh_por_request"] - wh) < 1e-6, nome
        assert abs(got["agua_world_l"] - agua) < 1e-6, nome


def test_agua_world_usa_formula_wcf():
    p = ecologits.PROFILES["pesado"]
    got = ecologits.compute_profile(p["p_ativo_b"], p["p_total_b"])
    _, _, agua = _cadeia(p["p_ativo_b"])
    assert abs(got["agua_world_l"] - agua) < 1e-6


def test_mundo_gwp_e_owid():
    assert abs(ecologits.WORLD_GWP_KG_PER_KWH - 0.458290) < 1e-9
    assert ecologits.WORLD_WUE_OFF_SITE == 3.908
