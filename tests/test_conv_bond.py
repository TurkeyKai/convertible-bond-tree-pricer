"""Unit tests for conv_bond."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from conv_bond import ConvertibleBondSpec, generate_conv_arb_memo, generate_html_report, price_convertible_bond
from conv_bond.cli import main as cli_main


class TestConvertibleBond(unittest.TestCase):
    def test_price_dominates_conversion_parity_and_put_floor(self) -> None:
        spec = ConvertibleBondSpec(spot=95.0)
        val = price_convertible_bond(spec, steps=100)
        self.assertGreaterEqual(val.price, val.conversion_parity - 1e-6)
        self.assertGreaterEqual(val.price, spec.put_price - 1e-6)
        self.assertTrue(0.0 < val.equity_delta < 1.0)

    def test_wider_credit_spread_lowers_convertible_price(self) -> None:
        tight = price_convertible_bond(ConvertibleBondSpec(credit_spread=0.01), steps=80)
        wide = price_convertible_bond(ConvertibleBondSpec(credit_spread=0.06), steps=80)
        self.assertGreater(tight.price, wide.price)
        self.assertGreater(tight.straight_bond_value, wide.straight_bond_value)

    def test_deep_itm_convertible_converges_to_conversion_parity(self) -> None:
        spec = ConvertibleBondSpec(spot=180.0, call_price=1150.0)
        val = price_convertible_bond(spec, steps=80)
        self.assertAlmostEqual(val.price, 1800.0, delta=5.0)
        self.assertGreater(val.equity_delta, 0.90)

    def test_higher_vol_increases_uncallable_convertible_value(self) -> None:
        low_v = price_convertible_bond(ConvertibleBondSpec(vol=0.15, call_price=9999.0), steps=80)
        high_v = price_convertible_bond(ConvertibleBondSpec(vol=0.45, call_price=9999.0), steps=80)
        self.assertGreater(high_v.price, low_v.price)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            price_convertible_bond(ConvertibleBondSpec(spot=-10.0))

    def test_warm_svg_html_report_generation(self) -> None:
        spec = ConvertibleBondSpec()
        val = price_convertible_bond(spec, steps=60)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cb.html"
            doc = generate_html_report(spec, val, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Convertible Bond", doc)

    def test_lm_studio_conv_arb_memo_live_mock(self) -> None:
        spec = ConvertibleBondSpec()
        val = price_convertible_bond(spec, steps=60)
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "Delta-hedge convertible to harvest balanced gamma."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            memo = generate_conv_arb_memo(spec, val)
        self.assertEqual(memo.source, "lm_studio")
        self.assertIn("Delta-hedge", memo.memo)

    def test_lm_studio_conv_arb_memo_offline_fallback(self) -> None:
        spec = ConvertibleBondSpec()
        val = price_convertible_bond(spec, steps=60)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            memo = generate_conv_arb_memo(spec, val, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(memo.source, "offline_fallback")
        self.assertIn("Convertible Bond Arbitrage", memo.memo)

    def test_cli_with_lm_studio_flag(self) -> None:
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            rc = cli_main(["--spot", "95", "--lm-studio"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
