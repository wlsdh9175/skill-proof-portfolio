"""Unit tests for the BTT paper-trading strategy and backtest engine."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backtest import run_backtest
from data import PriceBar, load_csv_series
from strategy import Action, StrategyConfig, evaluate_signal


class TestStrategySignals(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = StrategyConfig(take_profit_pct=0.05, stop_loss_pct=-0.05, fee_rate=0.0005, cooldown_bars=2)

    def test_buy_when_no_position_and_no_cooldown(self) -> None:
        self.assertEqual(evaluate_signal(100.0, None, 0, self.cfg), Action.BUY)

    def test_hold_during_cooldown(self) -> None:
        self.assertEqual(evaluate_signal(100.0, None, 1, self.cfg), Action.HOLD)

    def test_take_profit_exact_boundary(self) -> None:
        self.assertEqual(evaluate_signal(105.0, 100.0, 0, self.cfg), Action.SELL_TAKE_PROFIT)

    def test_hold_zone_minus_four_percent(self) -> None:
        self.assertEqual(evaluate_signal(96.0, 100.0, 0, self.cfg), Action.HOLD)

    def test_stop_loss_exact_boundary(self) -> None:
        self.assertEqual(evaluate_signal(95.0, 100.0, 0, self.cfg), Action.SELL_STOP_LOSS)

    def test_invalid_config_raises(self) -> None:
        with self.assertRaises(ValueError):
            StrategyConfig(take_profit_pct=-0.01)
        with self.assertRaises(ValueError):
            StrategyConfig(stop_loss_pct=0.02)


class TestBacktestEngine(unittest.TestCase):
    def test_executes_take_profit_and_stop_loss(self) -> None:
        cfg = StrategyConfig(fee_rate=0.0, cooldown_bars=0, initial_capital_krw=1_000_000.0)
        bars = [
            PriceBar("t0", 100.0),  # BUY @ 100
            PriceBar("t1", 103.0),  # HOLD
            PriceBar("t2", 105.0),  # TP SELL @ 105 (+5%)
            PriceBar("t3", 100.0),  # BUY @ 100
            PriceBar("t4", 96.0),   # HOLD (-4%)
            PriceBar("t5", 95.0),   # SL SELL @ 95 (-5%)
        ]
        result = run_backtest(bars, cfg)
        self.assertEqual(result.total_trades, 2)
        self.assertEqual(result.take_profit_trades, 1)
        self.assertEqual(result.stop_loss_trades, 1)
        # 1,000,000 * 1.05 * 0.95 = 997,500
        self.assertAlmostEqual(result.final_equity_krw, 997_500.0, places=0)

    def test_csv_loader_reads_valid_file(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("timestamp,close\n2026-12-01 00:00,0.0012\n2026-12-01 01:00,0.0013\n")
            path = Path(f.name)
        try:
            bars = load_csv_series(path)
            self.assertEqual(len(bars), 2)
            self.assertAlmostEqual(bars[1].price, 0.0013)
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
