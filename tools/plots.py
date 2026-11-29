"""Hình 1 + Bảng 3 – tỷ lệ (không thua / thắng) theo số iteration, mỗi c một đường (EX-F4, RE-AC3.3).

Đầu vào: các CSV do `python -m tictactoe.verify_mcts --threshold ... --csv ...` sinh ra, cột:
    board,k,opponent,iterations,c,rollout,final_policy,games,W,D,L,win_rate,no_loss_rate,avg_move_s,seed

Chạy (từ gốc repo Bai2):
    python -m tools.plots "data/sweep_c*.csv" --metric no_loss_rate \
        --out figures/hinh1_c_iteration --table tables/bang3_c_iteration.md
"""

from __future__ import annotations

import argparse
import csv
import glob
import math
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

METRICS = ("no_loss_rate", "win_rate", "score")
METRIC_LABELS = {
    "no_loss_rate": "Tỷ lệ không thua (W+D)/n",
    "win_rate": "Tỷ lệ thắng W/n",
    "score": "Điểm (W + 0.5·D)/n",
}
OPPONENT_LABELS = {"minimax": "Minimax", "perfect": "bộ giải tối ưu", "random": "người chơi ngẫu nhiên",
                   "self": "chính nó"}
INT_COLUMNS = ("board", "k", "iterations", "games", "W", "D", "L", "seed")
FLOAT_COLUMNS = ("c", "win_rate", "no_loss_rate", "avg_move_s")
MARKERS = ("o", "s", "^", "D", "v", "P")
LINESTYLES = ("-", "--", "-.", ":", "-", "--")


def wilson(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho tỷ lệ k/n; n = 0 → (nan, nan)."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return (max(0.0, center - half), min(1.0, center + half))


def load_rows(patterns: Sequence[str]) -> List[Dict[str, object]]:
    """Đọc mọi CSV khớp các mẫu (tự mở rộng glob vì PowerShell/cmd không làm việc này), ép kiểu số."""
    files: List[str] = []
    for pattern in patterns:
        matched = sorted(glob.glob(pattern))
        files += matched or ([pattern] if os.path.exists(pattern) else [])
    if not files:
        raise ValueError(f"Không có file CSV nào khớp {list(patterns)} – chạy python -m scripts.exp_c_sweep trước.")
    rows: List[Dict[str, object]] = []
    for path in files:
        with open(path, encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                for column in INT_COLUMNS:
                    if column in row:
                        row[column] = int(row[column])
                for column in FLOAT_COLUMNS:
                    if column in row:
                        row[column] = float(row[column])
                rows.append(row)
    return rows


def metric_value(row: Dict[str, object], metric: str) -> Tuple[float, float, float]:
    """(giá trị, cận dưới, cận trên CI 95%) của một dòng theo metric."""
    n, w, d = int(row["games"]), int(row["W"]), int(row["D"])
    if metric == "no_loss_rate":
        k = w + d
        value = k / n
    elif metric == "win_rate":
        k = w
        value = k / n
    elif metric == "score":
        value = (w + 0.5 * d) / n
        k = int(w + 0.5 * d)  # Wilson cho điểm là xấp xỉ (hoà tính nửa)
    else:
        raise ValueError(f"metric phải thuộc {METRICS}, nhận {metric!r}")
    lo, hi = wilson(k, n)
    return (value, lo, hi)


def build_figure(rows: Sequence[Dict[str, object]], metric: str, title: Optional[str] = None):
    """Dựng hình (fig, ax): mỗi c một đường, trục x log, thanh lỗi = CI Wilson 95%. Không ghi file."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    iterations_seen = set()
    lowest = 1.0
    c_values = sorted({r["c"] for r in rows})
    for i, c in enumerate(c_values):
        group = sorted((r for r in rows if r["c"] == c), key=lambda r: r["iterations"])
        x = [r["iterations"] for r in group]
        # Dịch nhẹ từng c theo trục x (trục log) để thanh lỗi các đường không đè lên nhau; nhãn trục vẫn đúng.
        shift = 1 + 0.04 * (i - (len(c_values) - 1) / 2)
        values = [metric_value(r, metric) for r in group]
        y = [v[0] for v in values]
        errors = [[v[0] - v[1] for v in values], [v[2] - v[0] for v in values]]
        ax.errorbar([xi * shift for xi in x], y, yerr=errors, marker=MARKERS[i % len(MARKERS)],
                    linestyle=LINESTYLES[i % len(LINESTYLES)], capsize=3, linewidth=1.6, label=f"c = {c:g}")
        iterations_seen.update(x)
        lowest = min([lowest] + [v[1] for v in values])

    ticks = sorted(iterations_seen)
    ax.set_xscale("log")
    ax.minorticks_off()                      # bỏ nhãn phụ kiểu "3×10¹" của trục log
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set_ylim(max(0.0, math.floor(lowest * 10) / 10 - 0.1), 1.03)   # vừa khít dữ liệu, không cắt CI
    ax.set_xlabel("Số iteration")
    ax.set_ylabel(METRIC_LABELS[metric])
    first = rows[0]
    ax.set_title(title or (f"Bàn {first['board']}×{first['board']} (k = {first['k']}) đấu "
                           f"{OPPONENT_LABELS.get(first['opponent'], first['opponent'])}, {first['games']} ván/điểm"))
    ax.legend(title="Hệ số c")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig, ax


def plot_c_iteration(rows: Sequence[Dict[str, object]], metric: str, out_prefix: str,
                     title: Optional[str] = None) -> List[str]:
    """Lưu <out_prefix>.png (200 dpi) và <out_prefix>.pdf; trả [png, pdf]."""
    import matplotlib.pyplot as plt

    fig, _ = build_figure(rows, metric, title)
    os.makedirs(os.path.dirname(os.path.abspath(out_prefix)), exist_ok=True)
    paths = [out_prefix + ".png", out_prefix + ".pdf"]
    fig.savefig(paths[0], dpi=200)
    fig.savefig(paths[1])
    plt.close(fig)
    return paths


def table_markdown(rows: Sequence[Dict[str, object]], metric: str) -> str:
    """Bảng 3: mỗi dòng một iteration, mỗi cột một c; ô = 'xx.x% (k/n)'."""
    c_values = sorted({r["c"] for r in rows})
    iterations = sorted({r["iterations"] for r in rows})
    lookup = {(r["c"], r["iterations"]): r for r in rows}
    lines = ["| Iteration | " + " | ".join(f"c = {c:g}" for c in c_values) + " |",
             "|---" * (len(c_values) + 1) + "|"]
    for it in iterations:
        cells = []
        for c in c_values:
            r = lookup.get((c, it))
            if r is None:
                cells.append("—")
                continue
            value = metric_value(r, metric)[0]
            if metric == "score":
                cells.append(f"{100 * value:.1f}% (W={r['W']}, D={r['D']})")
            else:
                k = r["W"] + r["D"] if metric == "no_loss_rate" else r["W"]
                cells.append(f"{100 * value:.1f}% ({k}/{r['games']})")
        lines.append(f"| {it} | " + " | ".join(cells) + " |")
    lines += ["", "Nguồn: data/sweep_c*.csv – python -m tools.plots", ""]
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover
        pass
    parser = argparse.ArgumentParser(description="Hình 1 + Bảng 3: iteration – tỷ lệ, mỗi c một đường")
    parser.add_argument("csv", nargs="+", help='CSV của verify_mcts, cho phép glob: "data/sweep_c*.csv"')
    parser.add_argument("--metric", choices=METRICS, default="no_loss_rate")
    parser.add_argument("--out", default="figures/hinh1_c_iteration", help="tiền tố file hình (không đuôi)")
    parser.add_argument("--table", default="tables/bang3_c_iteration.md")
    parser.add_argument("--title", default=None)
    args = parser.parse_args(argv)

    rows = load_rows(args.csv)
    paths = plot_c_iteration(rows, args.metric, args.out, args.title)
    os.makedirs(os.path.dirname(os.path.abspath(args.table)), exist_ok=True)
    with open(args.table, "w", encoding="utf-8") as handle:
        handle.write(table_markdown(rows, args.metric))
    print("Đã ghi:", *paths, args.table, sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
