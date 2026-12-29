"""CLI for Tsiveriotis-Fernandes Convertible Bond Pricer."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import ConvertibleBondSpec, price_convertible_bond
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Tsiveriotis-Fernandes Convertible Bond Binomial Tree Pricer")
    parser.add_argument("--spot", type=float, default=95.0)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    spec = ConvertibleBondSpec(spot=args.spot)
    val = price_convertible_bond(spec)
    print(f"=== Convertible Bond Tree Pricer (Spot=${args.spot:.2f}, Face=$1000, Ratio=10x) ===")
    print(f"  Price=${val.price:,.2f} | Floor=${val.straight_bond_value:,.2f} | Parity=${val.conversion_parity:,.2f} | Delta={val.equity_delta:.3f} | CS01=${val.credit_cs01:.3f}")
    if args.report is not None:
        generate_html_report(spec, val, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
