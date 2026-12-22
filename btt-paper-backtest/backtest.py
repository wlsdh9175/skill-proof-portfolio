"""Paper-trading backtest engine for the BTT threshold strategy."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from data import PriceBar
from strategy import Action, StrategyConfig, evaluate_signal


@dataclass(frozen=True)
class Trade:
    trade_id: int
    entry_time: str
    entry_price: float
    exit_time: str
    exit_price: float
    exit_reason: str
    holding_bars: int
    gross_return_pct: float
    net_return_pct: float
    pnl_krw: float


@dataclass(frozen=True)
class EquityPoint:
    timestamp: str
    price: float
    equity_krw: float
    buy_hold_krw: float
    drawdown_pct: float
    action: str


@dataclass(frozen=True)
class BacktestResult:
    symbol: str
    bars: int
    data_source: str
    initial_capital_krw: float
    final_equity_krw: float
    total_return_pct: float
    buy_hold_return_pct: float
    max_drawdown_pct: float
    buy_hold_max_drawdown_pct: float
    total_trades: int
    take_profit_trades: int
    stop_loss_trades: int
    open_position_at_end: bool
    win_rate_pct: float
    profit_factor: float | None
    avg_holding_bars: float
    trades: list[Trade]
    equity_curve: list[EquityPoint]

    def summary_dict(self) -> dict:
        data = asdict(self)
        data.pop("trades", None)
        data.pop("equity_curve", None)
        return data


def _max_drawdown(values: list[float]) -> float:
    peak = values[0]
    mdd = 0.0
    for v in values:
        if v > peak:
            peak = v
        dd = (v - peak) / peak
        if dd < mdd:
            mdd = dd
    return mdd


def run_backtest(
    bars: list[PriceBar],
    config: StrategyConfig,
    data_source: str = "synthetic",
) -> BacktestResult:
    """Run a deterministic paper-trading simulation over price bars."""
    if len(bars) < 2:
        raise ValueError("Need at least 2 price bars to run backtest.")

    cash = config.initial_capital_krw
    qty = 0.0
    entry_price: float | None = None
    entry_time: str | None = None
    entry_index: int | None = None
    entry_equity = config.initial_capital_krw
    cooldown = 0

    trades: list[Trade] = []
    equity_curve: list[EquityPoint] = []
    buy_hold_qty = (config.initial_capital_krw * (1.0 - config.fee_rate)) / bars[0].price

    peak_equity = config.initial_capital_krw
    for idx, bar in enumerate(bars):
        action = evaluate_signal(bar.price, entry_price, cooldown, config)

        if action == Action.BUY:
            entry_equity = cash
            investable = cash * (1.0 - config.fee_rate)
            qty = investable / bar.price
            cash = 0.0
            entry_price = bar.price
            entry_time = bar.timestamp
            entry_index = idx
        elif action in (Action.SELL_TAKE_PROFIT, Action.SELL_STOP_LOSS):
            assert entry_price is not None and entry_time is not None and entry_index is not None
            gross_proceeds = qty * bar.price
            net_proceeds = gross_proceeds * (1.0 - config.fee_rate)
            pnl_krw = net_proceeds - entry_equity
            gross_ret = (bar.price - entry_price) / entry_price
            net_ret = pnl_krw / entry_equity

            trades.append(
                Trade(
                    trade_id=len(trades) + 1,
                    entry_time=entry_time,
                    entry_price=entry_price,
                    exit_time=bar.timestamp,
                    exit_price=bar.price,
                    exit_reason="TAKE_PROFIT" if action == Action.SELL_TAKE_PROFIT else "STOP_LOSS",
                    holding_bars=idx - entry_index,
                    gross_return_pct=round(gross_ret * 100, 2),
                    net_return_pct=round(net_ret * 100, 2),
                    pnl_krw=round(pnl_krw, 0),
                )
            )
            cash = net_proceeds
            qty = 0.0
            entry_price = None
            entry_time = None
            entry_index = None
            cooldown = config.cooldown_bars
        else:
            if entry_price is None and cooldown > 0:
                cooldown -= 1

        equity = cash + qty * bar.price
        if equity > peak_equity:
            peak_equity = equity
        dd_pct = ((equity - peak_equity) / peak_equity) * 100.0
        bh_equity = buy_hold_qty * bar.price

        equity_curve.append(
            EquityPoint(
                timestamp=bar.timestamp,
                price=bar.price,
                equity_krw=round(equity, 2),
                buy_hold_krw=round(bh_equity, 2),
                drawdown_pct=round(dd_pct, 2),
                action=action.value,
            )
        )

    final_equity = equity_curve[-1].equity_krw
    final_bh = equity_curve[-1].buy_hold_krw
    bh_mdd = _max_drawdown([p.buy_hold_krw for p in equity_curve]) * 100.0
    strat_mdd = _max_drawdown([p.equity_krw for p in equity_curve]) * 100.0

    tp_count = sum(1 for t in trades if t.exit_reason == "TAKE_PROFIT")
    sl_count = sum(1 for t in trades if t.exit_reason == "STOP_LOSS")
    wins = sum(1 for t in trades if t.pnl_krw > 0)
    gross_profit = sum(t.pnl_krw for t in trades if t.pnl_krw > 0)
    gross_loss = abs(sum(t.pnl_krw for t in trades if t.pnl_krw < 0))
    profit_factor = round(gross_profit / gross_loss, 2) if gross_loss > 0 else None
    avg_hold = round(sum(t.holding_bars for t in trades) / len(trades), 1) if trades else 0.0
    win_rate = round((wins / len(trades)) * 100.0, 1) if trades else 0.0

    return BacktestResult(
        symbol=config.symbol,
        bars=len(bars),
        data_source=data_source,
        initial_capital_krw=config.initial_capital_krw,
        final_equity_krw=round(final_equity, 0),
        total_return_pct=round(((final_equity / config.initial_capital_krw) - 1.0) * 100.0, 2),
        buy_hold_return_pct=round(((final_bh / config.initial_capital_krw) - 1.0) * 100.0, 2),
        max_drawdown_pct=round(strat_mdd, 2),
        buy_hold_max_drawdown_pct=round(bh_mdd, 2),
        total_trades=len(trades),
        take_profit_trades=tp_count,
        stop_loss_trades=sl_count,
        open_position_at_end=entry_price is not None,
        win_rate_pct=win_rate,
        profit_factor=profit_factor,
        avg_holding_bars=avg_hold,
        trades=trades,
        equity_curve=equity_curve,
    )
