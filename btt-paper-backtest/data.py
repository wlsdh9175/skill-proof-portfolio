"""Data generation (synthetic) and CSV loading utilities."""

from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path


@dataclass(frozen=True)
class PriceBar:
    timestamp: str
    price: float


def generate_synthetic_btt_series(
    bars: int = 360,
    start_price: float = 0.00120,
    seed: int = 42,
    start_time: str = "2026-11-01 00:00",
) -> list[PriceBar]:
    """Generate a deterministic, SYNTHETIC BTT/KRW hourly close series.

    Regimes alternate between sideways consolidation, gradual rallies,
    sharp pullbacks, and recoveries so both +5% take-profit and -5% stop-loss
    paths are exercised during simulation.
    """
    if bars <= 1:
        raise ValueError("bars must be greater than 1.")
    if start_price <= 0:
        raise ValueError("start_price must be positive.")

    rng = random.Random(seed)
    t0 = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
    series: list[PriceBar] = []
    price = start_price

    for i in range(bars):
        # Cycle through realistic crypto regimes: calm -> up -> whipsaw -> drop -> rebound
        phase = (i // 45) % 4
        if phase == 0:
            drift = 0.0008
            vol = 0.014
        elif phase == 1:
            drift = -0.0010
            vol = 0.015
        elif phase == 2:
            drift = 0.0004 * math.sin(i / 4.0)
            vol = 0.017
        else:
            drift = 0.0005
            vol = 0.014

        shock = rng.gauss(drift, vol)
        price = max(start_price * 0.4, price * (1.0 + shock))
        ts = (t0 + timedelta(hours=i)).strftime("%Y-%m-%d %H:%M")
        series.append(PriceBar(timestamp=ts, price=round(price, 7)))

    return series


def load_csv_series(
    csv_path: str | Path,
    timestamp_col: str = "timestamp",
    price_col: str = "close",
) -> list[PriceBar]:
    """Load price bars from a real CSV file.

    Expected columns default to `timestamp` and `close`.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    bars: list[PriceBar] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file has no header row.")
        if timestamp_col not in reader.fieldnames or price_col not in reader.fieldnames:
            raise ValueError(
                f"CSV must contain columns '{timestamp_col}' and '{price_col}'. "
                f"Found: {reader.fieldnames}"
            )
        for row in reader:
            ts = (row[timestamp_col] or "").strip()
            raw_price = (row[price_col] or "").strip().replace(",", "")
            if not ts or not raw_price:
                continue
            price = float(raw_price)
            if price <= 0:
                raise ValueError(f"Invalid non-positive price {price} at {ts}.")
            bars.append(PriceBar(timestamp=ts, price=price))

    if len(bars) < 2:
        raise ValueError("CSV must contain at least 2 valid price rows.")
    return bars
