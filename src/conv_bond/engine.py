"""Zero-dependency Tsiveriotis-Fernandes (1998) Binomial Tree Convertible Bond Pricer."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class ConvertibleBondSpec:
    face: float = 1000.0
    coupon_rate: float = 0.03  # annual coupon
    maturity_years: float = 5.0
    conversion_ratio: float = 10.0  # shares per bond (conversion price = 100)
    spot: float = 95.0
    vol: float = 0.30
    risk_free_rate: float = 0.04
    credit_spread: float = 0.025
    call_price: float = 1150.0  # issuer call price
    put_price: float = 920.0  # investor put price


@dataclass(frozen=True)
class ConvertibleValuation:
    price: float
    straight_bond_value: float
    conversion_parity: float
    conversion_premium_pct: float
    option_value_above_floor: float
    equity_delta: float
    credit_cs01: float


def straight_bond_floor(spec: ConvertibleBondSpec, freq: int = 2) -> float:
    """Discounted straight bond floor at risky yield (r + credit_spread)."""
    y = spec.risk_free_rate + spec.credit_spread
    n = max(1, int(round(spec.maturity_years * freq)))
    c = spec.face * spec.coupon_rate / freq
    pv = sum(c * math.exp(-y * (k / freq)) for k in range(1, n + 1))
    pv += spec.face * math.exp(-y * spec.maturity_years)
    return pv


def _tf_tree_price(spec: ConvertibleBondSpec, steps: int = 120) -> float:
    """Tsiveriotis-Fernandes (1998) tree splitting value into equity (r) and cash-only (r+s) components."""
    dt = spec.maturity_years / steps
    u = math.exp(spec.vol * math.sqrt(dt))
    d = 1.0 / u
    p = (math.exp(spec.risk_free_rate * dt) - d) / (u - d)
    if not (0.0 < p < 1.0):
        raise ValueError("Invalid risk-neutral probability in tree; increase steps")
    df_rf = math.exp(-spec.risk_free_rate * dt)
    df_risky = math.exp(-(spec.risk_free_rate + spec.credit_spread) * dt)
    coupon_step = spec.face * spec.coupon_rate * dt

    # Terminal payoff at maturity
    v_tot: List[float] = []
    v_cash: List[float] = []
    for j in range(steps + 1):
        s_t = spec.spot * (u ** j) * (d ** (steps - j))
        conv = spec.conversion_ratio * s_t
        redemp = spec.face + coupon_step
        if conv >= redemp:
            v_tot.append(conv)
            v_cash.append(0.0)
        else:
            v_tot.append(redemp)
            v_cash.append(redemp)

    # Backward induction
    for i in range(steps - 1, -1, -1):
        next_tot: List[float] = []
        next_cash: List[float] = []
        for j in range(i + 1):
            s_ij = spec.spot * (u ** j) * (d ** (i - j))
            conv = spec.conversion_ratio * s_ij

            eq_up = v_tot[j + 1] - v_cash[j + 1]
            eq_dn = v_tot[j] - v_cash[j]
            hold_eq = df_rf * (p * eq_up + (1.0 - p) * eq_dn)
            hold_cash = df_risky * (p * v_cash[j + 1] + (1.0 - p) * v_cash[j]) + coupon_step
            hold = hold_eq + hold_cash

            # Issuer call (holder may convert upon call) & investor put/convert
            val = min(hold, max(spec.call_price, conv))
            val = max(val, conv, spec.put_price)

            if abs(val - conv) < 1e-9:
                c_comp = 0.0
            elif abs(val - spec.put_price) < 1e-9 or abs(val - spec.call_price) < 1e-9:
                c_comp = val
            else:
                c_comp = hold_cash
            next_tot.append(val)
            next_cash.append(c_comp)
        v_tot, v_cash = next_tot, next_cash

    return v_tot[0]


def price_convertible_bond(spec: ConvertibleBondSpec, steps: int = 120) -> ConvertibleValuation:
    """Price convertible bond and compute delta, CS01, straight bond floor & conversion premium."""
    if spec.face <= 0.0 or spec.spot <= 0.0 or spec.vol <= 0.0 or spec.maturity_years <= 0.0:
        raise ValueError("face, spot, vol, and maturity_years must be positive")
    px = _tf_tree_price(spec, steps=steps)
    floor = straight_bond_floor(spec)
    parity = spec.conversion_ratio * spec.spot
    prem_pct = ((px / parity) - 1.0) * 100.0 if parity > 0 else 0.0

    ds = spec.spot * 0.01
    p_up = _tf_tree_price(ConvertibleBondSpec(**{**spec.__dict__, "spot": spec.spot + ds}), steps=steps)
    p_dn = _tf_tree_price(ConvertibleBondSpec(**{**spec.__dict__, "spot": spec.spot - ds}), steps=steps)
    delta = (p_up - p_dn) / (2.0 * ds * spec.conversion_ratio)

    p_cs = _tf_tree_price(ConvertibleBondSpec(**{**spec.__dict__, "credit_spread": spec.credit_spread + 1e-4}), steps=steps)
    cs01 = px - p_cs

    return ConvertibleValuation(
        price=px,
        straight_bond_value=floor,
        conversion_parity=parity,
        conversion_premium_pct=prem_pct,
        option_value_above_floor=px - max(floor, parity),
        equity_delta=delta,
        credit_cs01=cs01,
    )
