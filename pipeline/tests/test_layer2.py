"""Camada 2: normalizacao PONDERADA (propriedade central da metodologia).

soma(utilizadores x indice) = soma(utilizadores) -> o valor do slider e a
media global real por utilizador ativo; total mundial = utilizadores x slider.
"""
from conftest import PACK_PATH


def _ativos(pack):
    return {k: v for k, v in pack["paises"].items() if v.get("indice_intensidade")}


def test_normalizacao_ponderada(pack):
    ativos = _ativos(pack)
    left = sum(v["utilizadores_ativos"] * v["indice_intensidade"] for v in ativos.values())
    right = sum(v["utilizadores_ativos"] for v in ativos.values())
    assert abs(left - right) / right < 1e-3, f"{left} != {right}"


def test_total_mundial_e_utilizadores_x_base(pack):
    base = pack["meta"]["parametros"]["requests_por_utilizador_dia_base"]
    ativos = _ativos(pack)
    total = sum(v["requests_dia_base"] for v in ativos.values())
    users = sum(v["utilizadores_ativos"] for v in ativos.values())
    assert abs(total - users * base) / (users * base) < 1e-6


def test_todos_com_proxy_sao_intensity_assumed(pack):
    """Fallback PIB per capita => estado intensityAssumed (nunca observed)."""
    for iso, v in _ativos(pack).items():
        assert v["estado"] in ("intensityAssumed", "regionalAverage"), \
            f"{iso}: {v['estado']} com intensidade assumida"


def test_utilizadores_dao_conta_da_cadeia(pack):
    for iso, v in _ativos(pack).items():
        users = v["ai_user_share"] * v["populacao_ativa"]
        assert abs(users - v["utilizadores_ativos"]) / v["utilizadores_ativos"] < 1e-3
        req = v["utilizadores_ativos"] * pack["meta"]["parametros"]["requests_por_utilizador_dia_base"] * v["indice_intensidade"]
        assert abs(req - v["requests_dia_base"]) / v["requests_dia_base"] < 1e-4


def test_36_regional_averages(pack):
    ra = [k for k, v in pack["paises"].items() if v["adocao"] == "regionalAverage"]
    assert len(ra) == 36, f"esperado 36 regionalAverage, tenho {len(ra)}"
