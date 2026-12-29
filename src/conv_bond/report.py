"""Warm editorial HTML + SVG report for Convertible Bond Tree Pricer."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

from .engine import ConvertibleBondSpec, ConvertibleValuation, price_convertible_bond


def _profile_svg(spec: ConvertibleBondSpec, curve: List[Tuple[float, float, float, float]]) -> str:
    w, h = 760, 270
    pad_l, pad_r, pad_t, pad_b = 64, 24, 24, 40
    s_min, s_max = curve[0][0], curve[-1][0]
    p_min = min(min(c[1], c[2], c[3]) for c in curve) * 0.92
    p_max = max(max(c[1], c[2], c[3]) for c in curve) * 1.05

    def sx(s: float) -> float:
        return pad_l + ((s - s_min) / max(1e-6, s_max - s_min)) * (w - pad_l - pad_r)

    def sy(v: float) -> float:
        return pad_t + ((p_max - v) / max(1e-6, p_max - p_min)) * (h - pad_t - pad_b)

    cb_pts = " ".join(f"{sx(s):.1f},{sy(cb):.1f}" for s, cb, _, _ in curve)
    par_pts = " ".join(f"{sx(s):.1f},{sy(par):.1f}" for s, _, par, _ in curve)
    fl_pts = " ".join(f"{sx(s):.1f},{sy(fl):.1f}" for s, _, _, fl in curve)
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{fl_pts}" fill="none" stroke="#a8a29e" stroke-width="2" stroke-dasharray="4,3"/>'
        f'<polyline points="{par_pts}" fill="none" stroke="#15803d" stroke-width="2" stroke-dasharray="4,3"/>'
        f'<polyline points="{cb_pts}" fill="none" stroke="#c2410c" stroke-width="3"/>'
        f'<text x="72" y="18" font-size="11" fill="#c2410c" font-weight="700">— Convertible Price</text>'
        f'<text x="200" y="18" font-size="11" fill="#15803d" font-weight="700">--- Conversion Parity</text>'
        f'<text x="340" y="18" font-size="11" fill="#78716c" font-weight="700">--- Bond Floor</text>'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Underlying Equity Spot Price ($)</text>'
        f'</svg>'
    )


def generate_html_report(spec: ConvertibleBondSpec, val: ConvertibleValuation, output_path: Optional[Path] = None) -> str:
    spots = [spec.spot * mult for mult in (0.5, 0.7, 0.85, 1.0, 1.15, 1.35, 1.6)]
    curve = []
    for s in spots:
        v = price_convertible_bond(ConvertibleBondSpec(**{**spec.__dict__, "spot": s}), steps=60)
        curve.append((s, v.price, v.conversion_parity, v.straight_bond_value))
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Convertible Bond Valuation Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
</style></head><body><div class="wrap">
<h1>Tsiveriotis-Fernandes Convertible Bond Pricer</h1>
<div class="kpis">
  <div class="kpi"><div class="lbl">Convertible Price</div><div class="val">${val.price:,.2f}</div></div>
  <div class="kpi"><div class="lbl">Bond Floor</div><div class="val">${val.straight_bond_value:,.2f}</div></div>
  <div class="kpi"><div class="lbl">Equity Delta</div><div class="val">{val.equity_delta:.3f}</div></div>
  <div class="kpi"><div class="lbl">Conv. Premium</div><div class="val">{val.conversion_premium_pct:.1f}%</div></div>
</div>
<h2>Convex Convertible Payoff Profile vs Bond Floor &amp; Parity</h2>
{_profile_svg(spec, curve)}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
