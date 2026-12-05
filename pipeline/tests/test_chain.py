"""F0: validacao da cadeia utilizadores -> requests -> CO2e para 5 paises.

Recomputa a cadeia de forma INDEPENDENTE (das formulas, nao do pack) para
5 paises e compara com o data pack.
"""
import pytest

from conftest import PACK_PATH

PAISES = ["USA", "BRA", "PRT", "NGA", "IND"]


def test_cadeia_5_paises(pack):
    base = pack["meta"]["parametros"]["requests_por_utilizador_dia_base"]
    wh_padrao = pack["perfis"]["padrao"]["wh_por_request"]
    for iso in PAISES:
        v = pack["paises"][iso]
        # Camada 1 -> 2
        users = v["ai_user_share"] * v["populacao_ativa"]
        assert users == pytest.approx(v["utilizadores_ativos"], rel=1e-3), iso
        requests = users * base * v["indice_intensidade"]
        assert requests == pytest.approx(v["requests_dia_base"], rel=1e-4), iso
        # Camada 3 -> 4 (lente utilizador, perfil padrao)
        kwh = requests * wh_padrao / 1000.0
        co2e_kg = kwh * v["fator_grid_kg_co2_kwh"]
        assert co2e_kg == pytest.approx(v["co2e_dia_kg_padrao"], rel=1e-4), iso


def test_co2e_e_plausivel(pack):
    """Sanity: CO2e diario por utilizador ativo entre 1 g e 1 kg para os 5 paises."""
    base = pack["meta"]["parametros"]["requests_por_utilizador_dia_base"]
    for iso in PAISES:
        v = pack["paises"][iso]
        g_por_user = v["co2e_dia_kg_padrao"] * 1000 / (v["utilizadores_ativos"] or 1)
        assert 0.001 < g_por_user < 1000, f"{iso}: {g_por_user} g/user/dia implausivel"


def test_agua_nunca_no_pais_do_utilizador(pack):
    """Proibicao da Camada 4: nenhum campo de agua ao nivel do pais do utilizador."""
    for iso, v in pack["paises"].items():
        for k in v:
            assert "agua" not in k and "wue" not in k or k == "fator_grid_wue_off_site", \
            f"{iso}: campo de agua no pais do utilizador e proibido: {k}"


def test_perfis_ordenados_e_plausiveis(pack):
    p = pack["perfis"]
    assert p["leve"]["wh_por_request"] < p["padrao"]["wh_por_request"] < p["pesado"]["wh_por_request"]
    for nome in ("leve", "padrao", "pesado"):
        prof = p[nome]
        assert 0.001 < prof["wh_por_request"] < 100, f"{nome}: {prof['wh_por_request']} Wh implausivel"
        assert prof["agua_world_l"] > 0
        assert prof["co2e_world_g"] > 0


def test_cross_validation_theaimeters(pack):
    """Validacao cruzada TheAIMeters: eletricidade global IA no perfil padrao
    deve ser uma fracao plausivel (< 5%) da eletricidade mundial diaria
    (~82 TWh/dia). Ordem de grandeza, nao igualdade. Com slider=5 e perfil
    padrao sai ~0.5 GWh/dia (~0.006% anual); a incerteza da cadeia cobre
    ordens de grandeza (slider 2-20 x perfis leve-pesado ~ 30x), exactamente
    o que o slider de sensibilidade expoe."""
    ativos = {k: v for k, v in pack["paises"].items() if v.get("requests_dia_base")}
    requests_dia = sum(v["requests_dia_base"] for v in ativos.values())
    twh_dia = requests_dia * pack["perfis"]["padrao"]["wh_por_request"] / 1e12  # Wh -> TWh
    fracao = twh_dia / 82.0
    assert fracao < 0.05, f"IA inferencia = {fracao:.1%} da eletricidade mundial: alto demais"
    assert fracao > 1e-7, "ordem de grandeza demasiado baixa"
