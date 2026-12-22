"""CLI entry point to run the BTT paper-trading backtest and save charts."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from backtest import BacktestResult, run_backtest
from data import generate_synthetic_btt_series, load_csv_series
from strategy import StrategyConfig


def _configure_korean_font() -> None:
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def save_outputs(result: BacktestResult, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Summary JSON
    summary_path = out_dir / "summary.json"
    summary_path.write_text(
        json.dumps(result.summary_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. Trades CSV
    trades_path = out_dir / "trades.csv"
    with trades_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "trade_id",
                "entry_time",
                "entry_price",
                "exit_time",
                "exit_price",
                "exit_reason",
                "holding_bars",
                "gross_return_pct",
                "net_return_pct",
                "pnl_krw",
            ]
        )
        for t in result.trades:
            writer.writerow(
                [
                    t.trade_id,
                    t.entry_time,
                    t.entry_price,
                    t.exit_time,
                    t.exit_price,
                    t.exit_reason,
                    t.holding_bars,
                    t.gross_return_pct,
                    t.net_return_pct,
                    int(t.pnl_krw),
                ]
            )

    # 3. Equity Curve + Drawdown Chart
    _configure_korean_font()
    xs = list(range(len(result.equity_curve)))
    eq = [p.equity_krw / 10_000 for p in result.equity_curve]
    bh = [p.buy_hold_krw / 10_000 for p in result.equity_curve]
    dd = [p.drawdown_pct for p in result.equity_curve]

    tp_x = [i for i, p in enumerate(result.equity_curve) if p.action == "SELL_TAKE_PROFIT"]
    tp_y = [eq[i] for i in tp_x]
    sl_x = [i for i, p in enumerate(result.equity_curve) if p.action == "SELL_STOP_LOSS"]
    sl_y = [eq[i] for i in sl_x]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10.5, 6.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]}
    )
    fig.patch.set_facecolor("#FFFFFF")

    ax1.plot(xs, eq, color="#2563EB", linewidth=2.0, label="규칙 기반 가상매매 (+5% / -5%)")
    ax1.plot(xs, bh, color="#9CA3AF", linewidth=1.4, linestyle="--", label="단순 보유 (Buy & Hold)")
    if tp_x:
        ax1.scatter(tp_x, tp_y, color="#16A34A", s=34, zorder=5, label=f"익절 매도 ({len(tp_x)}회)")
    if sl_x:
        ax1.scatter(sl_x, sl_y, color="#DC2626", s=34, marker="x", zorder=5, label=f"손절 매도 ({len(sl_x)}회)")

    ax1.set_title(
        f"BTT-KRW 페이퍼 트레이딩 시뮬레이션 ({'합성 데이터' if result.data_source == 'synthetic' else 'CSV 데이터'}, {result.bars}시간)",
        fontsize=12.5,
        fontweight="bold",
        color="#111827",
        pad=12,
    )
    ax1.set_ylabel("평가 자산 (만 원)", fontsize=10, color="#374151")
    ax1.grid(True, color="#E5E7EB", linewidth=0.7)
    ax1.legend(loc="best", frameon=True, facecolor="#F9FAFB", edgecolor="#E5E7EB", fontsize=9)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.fill_between(xs, dd, 0, color="#FCA5A5", alpha=0.45)
    ax2.plot(xs, dd, color="#DC2626", linewidth=1.2)
    ax2.set_ylabel("낙폭 (%)", fontsize=10, color="#374151")
    ax2.set_xlabel("경과 시간 (bar, 1시간 단위)", fontsize=10, color="#374151")
    ax2.grid(True, color="#E5E7EB", linewidth=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.text(
        0.5,
        0.01,
        f"※ 실제 거래 수익이 아닌 가상매매 시뮬레이션 결과입니다 | 전략 수익률: {result.total_return_pct:+.2f}% · MDD: {result.max_drawdown_pct:.2f}% · 승률: {result.win_rate_pct:.1f}%",
        ha="center",
        fontsize=8.5,
        color="#6B7280",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(out_dir / "equity_curve.png", dpi=160, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="BTT paper-trading backtest simulator")
    parser.add_argument("--csv", type=str, default=None, help="Optional CSV file path (uses synthetic series if omitted)")
    parser.add_argument("--timestamp-col", type=str, default="timestamp")
    parser.add_argument("--price-col", type=str, default="close")
    parser.add_argument("--bars", type=int, default=360, help="Number of hourly bars for synthetic mode")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--tp", type=float, default=0.05, help="Take-profit threshold (default 0.05 = +5%)")
    parser.add_argument("--sl", type=float, default=-0.05, help="Stop-loss threshold (default -0.05 = -5%)")
    parser.add_argument("--fee", type=float, default=0.0005, help="Per-side fee rate (default 0.0005)")
    parser.add_argument("--capital", type=float, default=1_000_000.0)
    parser.add_argument("--cooldown", type=int, default=2)
    parser.add_argument("--out-dir", type=str, default="outputs")
    args = parser.parse_args()

    config = StrategyConfig(
        take_profit_pct=args.tp,
        stop_loss_pct=args.sl,
        fee_rate=args.fee,
        initial_capital_krw=args.capital,
        cooldown_bars=args.cooldown,
    )

    if args.csv:
        bars = load_csv_series(args.csv, args.timestamp_col, args.price_col)
        source = f"csv:{args.csv}"
    else:
        bars = generate_synthetic_btt_series(bars=args.bars, seed=args.seed)
        source = "synthetic"

    result = run_backtest(bars, config, data_source=source)
    save_outputs(result, Path(args.out_dir))

    print("=== BTT Paper-Trading Backtest Summary ===")
    print(json.dumps(result.summary_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
