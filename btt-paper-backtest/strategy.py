"""Rule-based strategy definitions for the BTT paper-trading simulator.

This module implements the exact exit rules defined by the user:
- Take-profit: sell 100% when return >= +5.0%
- Hold zone: hold when -5.0% < return < +5.0% (watching sideways moves)
- Stop-loss: sell 100% immediately when return <= -5.0%

All simulations use synthetic data by default (or a user-supplied CSV) and
are strictly for educational / portfolio demonstration purposes.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Action(str, Enum):
    HOLD = "HOLD"
    BUY = "BUY"
    SELL_TAKE_PROFIT = "SELL_TAKE_PROFIT"
    SELL_STOP_LOSS = "SELL_STOP_LOSS"


@dataclass(frozen=True)
class StrategyConfig:
    """Immutable configuration for the threshold-based BTT strategy."""

    symbol: str = "BTT-KRW"
    take_profit_pct: float = 0.05  # +5% unconditional exit
    stop_loss_pct: float = -0.05  # -5% unconditional stop-loss
    fee_rate: float = 0.0005  # 0.05% exchange fee per side (Upbit KRW typical)
    initial_capital_krw: float = 1_000_000.0
    cooldown_bars: int = 2  # bars to wait after exit before re-entering

    def __post_init__(self) -> None:
        if self.take_profit_pct <= 0:
            raise ValueError("take_profit_pct must be positive.")
        if self.stop_loss_pct >= 0:
            raise ValueError("stop_loss_pct must be negative.")
        if not (0.0 <= self.fee_rate < 0.05):
            raise ValueError("fee_rate must be in [0.0, 0.05).")
        if self.initial_capital_krw <= 0:
            raise ValueError("initial_capital_krw must be positive.")
        if self.cooldown_bars < 0:
            raise ValueError("cooldown_bars must be non-negative.")


def evaluate_signal(
    current_price: float,
    entry_price: float | None,
    cooldown_remaining: int,
    config: StrategyConfig,
) -> Action:
    """Return the trading action for the current bar.

    Parameters
    ----------
    current_price:
        Observed price at the current bar (> 0).
    entry_price:
        Average entry price if holding a position, otherwise None.
    cooldown_remaining:
        Remaining bars to wait before opening a new position.
    config:
        Strategy thresholds and parameters.
    """
    if current_price <= 0:
        raise ValueError("current_price must be positive.")

    if entry_price is None:
        return Action.BUY if cooldown_remaining == 0 else Action.HOLD

    if entry_price <= 0:
        raise ValueError("entry_price must be positive when provided.")

    ret = (current_price - entry_price) / entry_price
    if ret >= config.take_profit_pct - 1e-12:
        return Action.SELL_TAKE_PROFIT
    if ret <= config.stop_loss_pct + 1e-12:
        return Action.SELL_STOP_LOSS
    return Action.HOLD
