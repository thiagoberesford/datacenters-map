#!/usr/bin/env python3
"""Prototipo F0 do motor de tempo real (Camada 5).

Demonstra, na consola, a integral da curva diurna:
- contadores por pais a partir da meia-noite LOCAL (rollover);
- idempotencia: recalcular do relogio nao acumula drift;
- curvas diferentes semana vs fim de semana;
- contador global nunca chega a zero (paises rolam a horas diferentes).

Correr: python3 pipeline/engine_prototype.py
"""
import json
import os
from datetime import datetime, timedelta, timezone

import engine

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACK = os.path.join(ROOT, "data", "data-pack.json")


def fmt(n):
    return f"{n:>15,.0f}"


def main():
    pack = json.load(open(PACK, encoding="utf-8"))
    countries = pack["paises"]
    base = pack["meta"]["parametros"]["requests_por_utilizador_dia_base"]

    # 1. Curvas normalizadas
    curves = engine.get_curves()
    for name, c in curves.items():
        s = sum(c)
        assert abs(s - 1.0) < 1e-12, f"{name}: soma {s}"
        print(f"[curva] {name}: soma = {s:.12f}  pico hora {c.index(max(c)):02d}h  minimo hora {c.index(min(c)):02d}h")

    # 2. Contador de Portugal ao longo de um dia (terça e sábado), hora a hora
    pt = countries["PRT"]["requests_dia_base"]
    tz_name = countries["PRT"]["timezone"]
    print(f"\n[Portugal] baseline dia = {pt:,.0f} requests  (fuso {tz_name})")
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(tz_name)
    # ao longo do dia: segunda-feira vs sabado
    tue = datetime(2026, 3, 10, 0, 0, 0, tzinfo=tz)
    sat = datetime(2026, 3, 14, 0, 0, 0, tzinfo=tz)
    for frac in (0.0, 0.25, 0.5, 0.75, 0.999, 1.0):
        d = timedelta(days=frac)
        a_tue = engine.accumulated(pt, curves["w_semana"], tue + d)
        a_sat = engine.accumulated(pt, curves["w_fim_de_semana"], sat + d)
        print(f"{(tue+d).strftime('%H:%M'):>12} {a_tue:>18,.0f} {a_sat:>24,.0f}")

    # 3. Idempotencia: chamar 1000x nao acumula drift
    now = datetime(2026, 3, 10, 15, 30, 0, tzinfo=timezone.utc)
    v1 = engine.country_accumulated_by_name(pt, tz_name, now)
    for _ in range(1000):
        v2 = engine.country_accumulated_by_name(pt, tz_name, now)
    assert v1 == v2, "drift detetado"
    print(f"\n[idempotencia] 1000 recalculos do mesmo instante -> {v2:,.0f} (sem drift)")

    # 4. Rollover a meia-noite local
    v_before = engine.country_accumulated_by_name(pt, tz_name,
                  datetime(2026, 3, 10, 23, 59, 59, tzinfo=timezone.utc))
    v_after = engine.country_accumulated_by_name(pt, tz_name,
                  datetime(2026, 3, 11, 0, 0, 1, tzinfo=timezone.utc))
    print(f"[rollover] 23:59:59 -> {v_before:,.0f} | 00:00:01 -> {v_after:,.0f} (reset a meia-noite local)")

    # 5. Contador global nunca chega a zero
    active = [(iso, v["requests_dia_base"], v["timezone"])
              for iso, v in countries.items() if v.get("requests_dia_base") and v.get("timezone")]
    global_min = None
    for minute in range(0, 24 * 60, 5):
        now = datetime(2026, 3, 10, 0, 0, 0, tzinfo=timezone.utc) + timedelta(minutes=minute)
        total = sum(engine.country_accumulated_by_name(base_day, tz, now)
                    for _, base_day, tz in active)
        if global_min is None or total < global_min[0]:
            global_min = (total, now)
    print(f"[global] minimo em 24h: {global_min[0]:,.0f} requests as {global_min[1]:%H:%M} UTC "
          f"(soma de {len(active)} paises; nunca zero)")

    # 6. Slider: cadeia multiplicativa
    users = sum(v.get("utilizadores_ativos", 0) for v in countries.values() if v.get("requests_dia_base"))
    for slider in (2, 5, 20):
        total = users * slider
        print(f"[slider] {slider:>2} req/utilizador/dia -> {total:,.0f} requests/dia globais")


if __name__ == "__main__":
    main()
