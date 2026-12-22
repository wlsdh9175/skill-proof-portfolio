"""Build SQLite DB from schema.sql + seed.sql, execute queries.sql, write RESULTS.md and chart."""

from __future__ import annotations

import csv
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "expense_sample.db"
OUT_DIR = ROOT / "outputs"


def _md_table(headers: list[str], rows: list[tuple]) -> str:
    if not rows:
        return "_결과 없음_"
    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = []
    for r in rows:
        cells = []
        for v in r:
            if v is None:
                cells.append("—")
            elif isinstance(v, int):
                cells.append(f"{v:,}")
            else:
                cells.append(str(v))
        body_lines.append("| " + " | ".join(cells) + " |")
    return "\n".join([header_line, sep_line, *body_lines])


def _split_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split queries.sql by `-- QN:` comment headers."""
    pattern = re.compile(r"^--\s*(Q\d+:.*)$", re.MULTILINE)
    matches = list(pattern.finditer(sql_text))
    items: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        title = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        body = sql_text[start:end].strip()
        items.append((title, body))
    return items


def _save_monthly_chart(conn: sqlite3.Connection) -> None:
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    rows = conn.execute(
        """
        SELECT strftime('%Y-%m', t.tx_date) AS ym, m.category, SUM(t.amount_krw) AS amt
        FROM transactions t
        JOIN merchants m ON m.merchant_id = t.merchant_id
        GROUP BY ym, m.category
        ORDER BY ym
        """
    ).fetchall()

    months = sorted({r[0] for r in rows})
    categories = ["쇼핑", "통신/공과금", "교통", "식비", "구독", "카페", "기타"]
    colors = {
        "쇼핑": "#2563EB",
        "통신/공과금": "#4B5563",
        "교통": "#0891B2",
        "식비": "#16A34A",
        "구독": "#7C3AED",
        "카페": "#D97706",
        "기타": "#9CA3AF",
    }
    matrix = {cat: [0.0] * len(months) for cat in categories}
    m_idx = {m: i for i, m in enumerate(months)}
    for ym, cat, amt in rows:
        matrix[cat][m_idx[ym]] += amt / 10_000.0

    fig, ax = plt.subplots(figsize=(9.6, 4.9))
    fig.patch.set_facecolor("#FFFFFF")
    bottom = [0.0] * len(months)
    for cat in categories:
        vals = matrix[cat]
        ax.bar(months, vals, bottom=bottom, label=cat, color=colors[cat], width=0.58)
        bottom = [b + v for b, v in zip(bottom, vals)]

    for i, total in enumerate(bottom):
        ax.text(i, total + 0.8, f"{total:.1f}만", ha="center", va="bottom", fontsize=9, color="#111827")

    ax.set_title("월별·카테고리별 순지출 (합성 결제 데이터 70건, SQLite 분석)", fontsize=12, fontweight="bold", color="#111827", pad=12)
    ax.set_ylabel("순지출 (만 원)", fontsize=10, color="#374151")
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(ncol=4, frameon=True, facecolor="#F9FAFB", edgecolor="#E5E7EB", fontsize=8.5, loc="upper left")
    fig.text(0.5, 0.01, "※ 개인 실데이터가 없는 합성(synthetic) 70건 데이터셋 | 9월 아우터(-8.9만)·11월 부분환불(-2.4만) 반영 순지출", ha="center", fontsize=8.2, color="#6B7280")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_DIR / "monthly_category_spend.png", dpi=160, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((ROOT / "seed.sql").read_text(encoding="utf-8"))

    # Export synthetic CSV for companion R script
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_rows = conn.execute(
        """
        SELECT t.tx_id, t.tx_date, m.category, m.merchant_name, a.account_name, t.tx_type, t.amount_krw, t.memo
        FROM transactions t
        JOIN merchants m ON m.merchant_id = t.merchant_id
        JOIN accounts a ON a.account_id = t.account_id
        ORDER BY t.tx_id
        """
    ).fetchall()
    with (OUT_DIR / "transactions_synthetic.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tx_id", "tx_date", "category", "merchant_name", "account_name", "tx_type", "amount_krw", "memo"])
        w.writerows(csv_rows)

    queries = _split_queries((ROOT / "queries.sql").read_text(encoding="utf-8"))
    md_parts = [
        "# SQL 분석 실행 결과 (`sqlite3` " + sqlite3.sqlite_version + ")",
        "",
        "> **합성 데이터 안내**: 실제 개인 결제 내역이 아닌 익명화·합성 결제 데이터 **70건**(2026-07 ~ 2026-12)으로 실행한 실제 `sqlite3` 결과입니다.",
        "",
        "![월별·카테고리별 순지출](outputs/monthly_category_spend.png)",
        "",
    ]

    for title, sql in queries:
        cur = conn.execute(sql)
        headers = [d[0] for d in cur.description]
        rows = cur.fetchall()
        md_parts.append(f"## {title}")
        md_parts.append("")
        md_parts.append(_md_table(headers, rows))
        md_parts.append("")
        print(f"[OK] {title} -> {len(rows)} row(s)")

    (ROOT / "RESULTS.md").write_text("\n".join(md_parts), encoding="utf-8")
    _save_monthly_chart(conn)
    conn.close()
    print(f"Done. Exported {len(csv_rows)} rows to CSV and wrote RESULTS.md.")


if __name__ == "__main__":
    main()
