"""Tsiveriotis-Fernandes Convertible Bond Binomial Tree Pricer."""

from .engine import (
    ConvertibleBondSpec,
    ConvertibleValuation,
    price_convertible_bond,
    straight_bond_floor,
)
from .lm_studio import ConvArbDeskMemo, generate_conv_arb_memo
from .report import generate_html_report

__all__ = [
    "ConvertibleBondSpec",
    "ConvertibleValuation",
    "straight_bond_floor",
    "price_convertible_bond",
    "ConvArbDeskMemo",
    "generate_conv_arb_memo",
    "generate_html_report",
]
