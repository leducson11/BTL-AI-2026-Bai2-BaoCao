"""Hình 1 + Bảng 3 – tỷ lệ (không thua / thắng) theo số iteration, mỗi c một đường (EX-F4, RE-AC3.3).

Đầu vào: các CSV do `python -m tictactoe.verify_mcts --threshold ... --csv ...` sinh ra, cột:
    board,k,opponent,iterations,c,rollout,final_policy,games,W,D,L,win_rate,no_loss_rate,avg_move_s,seed

KHUNG cho Kiên: `main()` và hằng số đã VIẾT SẴN; các hàm còn lại `raise NotImplementedError` –
điền thân hàm cho tới khi `tools/test_plots.py` pass.

Chạy (từ gốc repo Bai2):
    python -m tools.plots "data/kien_sweep_c*.csv" --metric no_loss_rate \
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

# ----------------------------------------------------------------- VIẾT SẴN
METRICS = ("no_loss_rate", "win_rate", "score")
METRIC_LABELS = {
    "no_loss_rate": "Tỷ lệ không thua (W+D)/n",
    "win_rate": "Tỷ lệ thắng W/n",
    "score": "Điểm (W + 0.5·D)/n",
}
INT_COLUMNS = ("board", "k", "iterations", "games", "W", "D", "L", "seed")
FLOAT_COLUMNS = ("c", "win_rate", "no_loss_rate", "avg_move_s")
MARKERS = ("o", "s", "^", "D", "v", "P")
LINESTYLES = ("-", "--", "-.", ":", "-", "--")


# ----------------------------------------------------------------- KIÊN VIẾT
def wilson(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho tỷ lệ k/n.

    Công thức: p = k/n;  mẫu = 1 + z²/n;  tâm = (p + z²/(2n)) / mẫu;
               nửa = z · sqrt(p(1−p)/n + z²/(4n²)) / mẫu;  trả (max(0, tâm − nửa), min(1, tâm + nửa)).
    n == 0 → (nan, nan).  Ví dụ: wilson(25, 50) ≈ (0.366, 0.634).
    """
    raise NotImplementedError("TODO Kiên: wilson()")


def load_rows(patterns: Sequence[str]) -> List[Dict[str, object]]:
    """Đọc mọi CSV khớp các mẫu (hỗ trợ glob, vì PowerShell/cmd KHÔNG tự mở rộng dấu *).

    Gợi ý: với mỗi pattern dùng sorted(glob.glob(pattern)) (nếu không khớp file nào mà pattern là
    đường dẫn có thật thì dùng chính nó); csv.DictReader(encoding="utf-8"); ép kiểu cột trong
    INT_COLUMNS → int, FLOAT_COLUMNS → float; các cột khác giữ chuỗi. Không có file nào → ValueError.
    """
    raise NotImplementedError("TODO Kiên: load_rows()")


def metric_value(row: Dict[str, object], metric: str) -> Tuple[float, float, float]:
    """(giá trị, cận dưới, cận trên) của một dòng theo metric.

    no_loss_rate: k = W + D;  win_rate: k = W;  score: giá trị = (W + 0.5·D)/n, CI tính bằng Wilson với
    k = W + 0.5·D làm tròn xuống (xấp xỉ, ghi chú trong báo cáo). n = games.
    metric không thuộc METRICS → ValueError.
    """
    raise NotImplementedError("TODO Kiên: metric_value()")


def build_figure(rows: Sequence[Dict[str, object]], metric: str, title: Optional[str] = None):
    """Dựng hình, trả (fig, ax) – KHÔNG ghi file (để test được).

    Gợi ý:
      import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt   ← import TRONG hàm
      - nhóm rows theo c (sắp tăng dần), trong mỗi nhóm sắp theo iterations;
      - mỗi c một đường: ax.errorbar(x, y, yerr=[y−lo, hi−y], marker=MARKERS[i], linestyle=LINESTYLES[i],
        capsize=3, label=f"c = {c:g}");
      - ax.set_xscale("log"); ax.minorticks_off()   ← tắt nhãn phụ kiểu "3×10¹" của trục log;
        ax.set_xticks(sorted x); ax.set_xticklabels([str(v) for v in x]);
      - ax.set_ylim(0, 1.05); ax.set_xlabel("Số iteration"); ax.set_ylabel(METRIC_LABELS[metric]);
      - ax.legend(); ax.grid(alpha=0.3);
      - title mặc định: f"Bàn {board}×{board} vs {opponent}, {games} ván/điểm".
    """
    raise NotImplementedError("TODO Kiên: build_figure()")


def plot_c_iteration(rows: Sequence[Dict[str, object]], metric: str, out_prefix: str,
                     title: Optional[str] = None) -> List[str]:
    """Gọi build_figure rồi lưu <out_prefix>.png (dpi=200) và <out_prefix>.pdf; tạo thư mục nếu chưa có;
    đóng hình (plt.close(fig)); trả [đường dẫn png, đường dẫn pdf]."""
    raise NotImplementedError("TODO Kiên: plot_c_iteration()")


def table_markdown(rows: Sequence[Dict[str, object]], metric: str) -> str:
    """Bảng 3 dạng Markdown: mỗi DÒNG một iteration (tăng dần), mỗi CỘT một c (tăng dần).

    Tiêu đề: | Iteration | c = 0.5 | c = 1 | c = 1.4 | c = 2 |   (dùng f"c = {c:g}")
    Ô: phần trăm 1 chữ số thập phân + (k/n), ví dụ "92.0% (46/50)" với k theo metric
       (no_loss: W+D, win: W; score: ghi "46.0% (W=0, D=46)").
    Cuối bảng: dòng trống + "Nguồn: data/kien_sweep_c*.csv – python -m tools.plots".
    """
    raise NotImplementedError("TODO Kiên: table_markdown()")


# ----------------------------------------------------------------- VIẾT SẴN
def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover
        pass
    parser = argparse.ArgumentParser(description="Hình 1 + Bảng 3: iteration – tỷ lệ, mỗi c một đường")
    parser.add_argument("csv", nargs="+", help='CSV của verify_mcts, cho phép glob: "data/kien_sweep_c*.csv"')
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
