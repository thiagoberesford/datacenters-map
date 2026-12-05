"""Camada 5: motor de tempo real (integral, curvas duplas, recalculo por relogio)."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import engine

UTC = timezone.utc


def test_curvas_normalizadas():
    for name, c in engine.get_curves().items():
        assert abs(sum(c) - 1.0) < 1e-12, name
        assert len(c) == 24


def test_acumulado_e_monotono_e_cobre_o_dia():
    curves = engine.get_curves()
    tz = ZoneInfo("Europe/Lisbon")
    for cname, curve in curves.items():
        prev = -1.0
        for h in range(24):
            dt = datetime(2026, 3, 10, h, 30, 0, tzinfo=tz)
            acc = engine.accumulated(1000.0, curve, dt)
            assert acc >= prev, f"{cname}: nao monotono na hora {h}"
            prev = acc
        # meia-noite local -> 0
        assert engine.accumulated(1000.0, curve, datetime(2026, 3, 10, 0, 0, 0, tzinfo=tz)) == 0.0
        # 23:59:59 -> quase o total
        end = engine.accumulated(1000.0, curve, datetime(2026, 3, 10, 23, 59, 59, tzinfo=tz))
        assert end > 999.0


def test_idempotente_sem_drift():
    now = datetime(2026, 3, 10, 15, 30, 0, tzinfo=UTC)
    v = engine.country_accumulated_by_name(1000.0, "Europe/Lisbon", now)
    for _ in range(1000):
        v2 = engine.country_accumulated_by_name(1000.0, "Europe/Lisbon", now)
    assert v == v2


def test_rollover_meia_noite_local():
    tz = "America/Sao_Paulo"
    v_antes = engine.country_accumulated_by_name(
        1000.0, tz, datetime(2026, 3, 10, 2, 59, 59, tzinfo=UTC))  # 23:59:59 local
    v_depois = engine.country_accumulated_by_name(
        1000.0, tz, datetime(2026, 3, 10, 3, 0, 1, tzinfo=UTC))    # 00:00:01 local
    assert v_antes > 990.0 and v_depois < 10.0


def test_semana_vs_fim_de_semana_diferem():
    # sexta 15h vs sabado 15h no mesmo pais
    tz = ZoneInfo("Europe/Lisbon")
    sex = datetime(2026, 3, 6, 15, 0, 0, tzinfo=UTC).astimezone(tz)
    sab = datetime(2026, 3, 7, 15, 0, 0, tzinfo=UTC).astimezone(tz)
    curves = engine.get_curves()
    assert not engine.is_weekend(sex) and engine.is_weekend(sab)
    a = engine.accumulated(1000.0, curves["w_semana"], sex)
    b = engine.accumulated(1000.0, curves["w_fim_de_semana"], sab)
    assert abs(a - b) > 1.0  # curvas genuinamente diferentes


def test_integral_e_a_parte_do_total():
    """acumulado(24h completas) = baseline_dia exato (integral da curva)."""
    curves = engine.get_curves()
    tz = ZoneInfo("Asia/Tokyo")
    for cname, curve in curves.items():
        # 23:59:59.999...
        dt = datetime(2026, 3, 10, 23, 59, 59, 999999, tzinfo=tz)
        acc = engine.accumulated(1000.0, curve, dt)
        assert abs(acc - 1000.0) < 0.01, cname
