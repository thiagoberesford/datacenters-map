"""Camada 5: motor de "tempo real" (integral da curva diurna).

Formulas do documento (operativas, nao modificar):
  pesos horarios w(h), normalizados: soma_{h=0..23} w(h) = 1
  duas curvas: w_semana (seg-sex) e w_fim_de_semana (sab-dom)
  dia = 24h a partir da meia-noite LOCAL do pais
  acumulado(t) = baseline_dia x [ soma_{h<H} w(h) + w(H) x (segundos_na_hora / 3600) ]

Recalculado a partir do relogio em cada frame (idempotente, sem drift,
sobrevive a tabs suspensas). Nunca incremental.
"""
from datetime import datetime, timedelta, timezone

# Curva diurna assumida (suposicao declarada, nao medida). Forma bimodal:
# arranque pela manha, pico de trabalho no fim da manha/tarde, uso pessoal ao
# fim do dia, minimo na madrugada. Valores crus; normalizados para soma = 1.
_WEEKDAY_RAW = [
    0.8, 0.6, 0.4, 0.3, 0.3, 0.5,   # 00-06
    1.5, 2.8, 4.2, 5.0, 5.2, 4.8,   # 06-12
    4.0, 4.2, 4.6, 4.4, 4.0, 4.2,   # 12-18
    5.0, 4.6, 3.2, 2.0, 1.4, 1.0,   # 18-24
]
# Fim de semana: comeca mais tarde, pico ao fim da tarde, menos amplitude.
_WEEKEND_RAW = [
    1.0, 0.8, 0.6, 0.4, 0.3, 0.3,   # 00-06
    0.5, 0.8, 1.4, 2.0, 2.4, 2.8,   # 06-12
    3.0, 3.2, 3.6, 4.0, 4.4, 4.6,   # 12-18
    5.0, 4.6, 3.6, 2.6, 2.0, 1.4,   # 18-24
]


def _normalize(raw):
    total = sum(raw)
    return [v / total for v in raw]


def get_curves():
    """Curvas normalizadas (soma = 1 em cada)."""
    return {
        "w_semana": _normalize(_WEEKDAY_RAW),
        "w_fim_de_semana": _normalize(_WEEKEND_RAW),
    }


def _local_now(tz, now=None):
    """Instante atual na tz IANA dada. `now` injetavel para testes."""
    if now is None:
        now = datetime.now(timezone.utc)
    return now.astimezone(tz)


def accumulated(baseline_day, curve, local_dt):
    """Integral da curva ate a hora local local_dt.

    baseline_day: total diario do pais (requests/dia ao slider atual)
    curve: lista de 24 pesos normalizados (soma = 1)
    local_dt: datetime AWARE na timezone local do pais
    """
    H = local_dt.hour
    secs_in_hour = local_dt.minute * 60 + local_dt.second + local_dt.microsecond / 1e6
    past = sum(curve[:H])
    return baseline_day * (past + curve[H] * (secs_in_hour / 3600.0))


def is_weekend(local_dt):
    return local_dt.weekday() >= 5


def country_accumulated(baseline_day, tz, now=None):
    local = _local_now(tz, now)
    curves = get_curves()
    curve = curves["w_fim_de_semana"] if is_weekend(local) else curves["w_semana"]
    return accumulated(baseline_day, curve, local)


def country_accumulated_by_name(baseline_day, tz_name, now=None):
    """Mesmo que country_accumulated, aceitando nome IANA ('Europe/Lisbon')."""
    from zoneinfo import ZoneInfo
    return country_accumulated(baseline_day, ZoneInfo(tz_name), now)
