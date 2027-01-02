"""Zero-dependency local LM Studio Convertible Arbitrage & Credit-Equity Desk Brief."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import ConvertibleBondSpec, ConvertibleValuation


@dataclass(frozen=True)
class ConvArbDeskMemo:
    """Structured Convertible Bond Arbitrage memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(spec: ConvertibleBondSpec, val: ConvertibleValuation) -> str:
    profile = (
        "EQUITY-LIKE (Deep ITM, High Delta)"
        if val.equity_delta >= 0.75
        else ("BALANCED HYBRID (Sweet-Spot Gamma / Convexity)" if val.equity_delta >= 0.35 else "BUSTED CREDIT-LIKE (Near Bond Floor)")
    )
    short_shares = val.equity_delta * spec.conversion_ratio
    return (
        f"Convertible Bond Arbitrage Desk Brief (Deterministic Offline Fallback) — {profile}\n"
        f"- Valuation & Cushion: Fair Price=${val.price:,.2f} vs Bond Floor=${val.straight_bond_value:,.2f} & "
        f"Conversion Parity=${val.conversion_parity:,.2f} (Conversion Premium={val.conversion_premium_pct:+.1f}%).\n"
        f"- Delta Hedge Sizing: Equity Delta={val.equity_delta:.3f} -> Short {short_shares:.2f} shares per $1,000 bond to isolate gamma/vol.\n"
        f"- Credit Sensitivity: CS01=${val.credit_cs01:.3f}/bp per $1,000 face (spread={spec.credit_spread*10000:.0f} bps); "
        f"hedge credit risk via 5Y single-name CDS or HY index.\n"
        f"- Call/Put Guardrail: Monitor issuer soft-call trigger at ${spec.call_price:,.0f} vs investor put floor at ${spec.put_price:,.0f}."
    )


def generate_conv_arb_memo(
    spec: ConvertibleBondSpec,
    val: ConvertibleValuation,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> ConvArbDeskMemo:
    """Query local LM Studio OpenAI-compatible API for a Convertible Arbitrage brief."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are a Convertible Bond Arbitrage Portfolio Manager. Write a concise 4-bullet desk brief:\n"
        f"Spot=${spec.spot:.2f}, Price=${val.price:,.2f}, Floor=${val.straight_bond_value:,.2f}, Parity=${val.conversion_parity:,.2f}\n"
        f"Premium={val.conversion_premium_pct:+.1f}%, EquityDelta={val.equity_delta:.3f}, CS01=${val.credit_cs01:.3f}, Call=${spec.call_price:,.0f}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior Convertible Bond Arbitrage Quant & Trader."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return ConvArbDeskMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return ConvArbDeskMemo(source="offline_fallback", model="deterministic-conv-arb", memo=_offline_fallback(spec, val))
