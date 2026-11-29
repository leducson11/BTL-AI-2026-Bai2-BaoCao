"""Sinh Bảng 2 (thắng/hoà/thua của MCTS), Bảng 4 (W, N, W/N tại gốc), Bảng 5 (chọn theo N vs W/N)
và Bảng 6 (rollout ngẫu nhiên vs heuristic) từ CSV.

    python -m tools.tables bang2 --out tables/bang2_mcts_wdl.md
    python -m tools.tables bang4 --out tables/bang4_root_stats.md
    python -m tools.tables bang5 --out tables/bang5_n_vs_wn.md
    python -m tools.tables bang6 --out tables/bang6_rollout.md

Đầu vào là CSV của `python -m tictactoe.verify_mcts ... --csv` (cột board,k,opponent,iterations,c,rollout,
final_policy,games,W,D,L,win_rate,no_loss_rate,avg_move_s,seed) và `data/rollout_toan_n20.csv`
(số liệu 10×10/15×15 gõ lại từ báo cáo rollout của repo nhóm, 10–20 ván/cấu hình).
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

INT_COLUMNS = ("board", "k", "iterations", "games", "W", "D", "L", "seed",
               "heuristic_W", "heuristic_L")
FLOAT_COLUMNS = ("c", "win_rate", "no_loss_rate", "avg_move_s", "iter_heuristic", "iter_random",
                 "heuristic_s_per_move", "random_s_per_move")

NEW = "MCTS c = 1.4, ưu tiên gốc: bật (TicTacToe_AI@e0a9b48)"
OLD = "MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8)"

# (đường dẫn, nhãn cấu hình, bắt buộc?)
BANG2_SOURCES: List[Tuple[str, str, bool]] = [
    ("data/mcts_3x3_minimax_5000.csv", NEW, True),
    ("data/old_threshold_perfect.csv", OLD, True),
    ("data/old_random_5000.csv", OLD, True),
    ("data/old_self_5000.csv", OLD, True),
    ("data/mcts_board9_minimax.csv", NEW, False),
    ("data/old_board15_random_100.csv", OLD, True),
]
BANG6_RANDOM = "data/rollout_random.csv"
BANG6_HEURISTIC = "data/rollout_heuristic.csv"
BANG6_TOAN = "data/rollout_toan_n20.csv"
OPPONENT_NAMES = {"minimax": "Minimax (tối ưu)", "perfect": "Bộ giải tối ưu", "random": "Ngẫu nhiên",
                  "self": "Chính nó"}


def wilson(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho k/n; n = 0 → (nan, nan)."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, center - half), min(1.0, center + half))


def load_csv(path: str) -> List[Dict[str, object]]:
    """Đọc một CSV, ép kiểu số. Không có file → FileNotFoundError có thông báo rõ."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Chưa có số liệu: {path} – chạy script tương ứng trong scripts/ trước.")
    rows = []
    with open(path, encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for col in INT_COLUMNS:
                if row.get(col, "") != "":
                    row[col] = int(float(row[col]))
            for col in FLOAT_COLUMNS:
                if row.get(col, "") != "":
                    row[col] = float(row[col])
            rows.append(row)
    return rows


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def board_label(row: Dict[str, object]) -> str:
    return f"{row['board']}×{row['board']}, k={row['k']}"


def opponent_label(row: Dict[str, object]) -> str:
    """MinimaxAI chỉ tối ưu trên 3×3 (tìm trọn); bàn lớn hơn nó tìm tới độ sâu 3 rồi dùng hàm lượng giá."""
    if row["opponent"] == "minimax" and int(row["board"]) > 3:
        return "Minimax (độ sâu 3)"
    return OPPONENT_NAMES.get(row["opponent"], row["opponent"])


def wdl_table(groups: Sequence[Tuple[str, List[Dict[str, object]]]], source: str) -> str:
    """Bảng 2. `groups` = [(nhãn cấu hình, rows)], giữ đúng thứ tự."""
    lines = ["| Cấu hình | Bàn | Đối thủ | Iteration | n | W | D | L | Tỷ lệ thắng | Không thua (CI 95%) | s/nước |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, rows in groups:
        for r in rows:
            n, w, d = r["games"], r["W"], r["D"]
            lo, hi = wilson(w + d, n)
            lines.append(
                f"| {label} | {board_label(r)} | {opponent_label(r)} | "
                f"{r['iterations']} | {n} | {w} | {d} | {r['L']} | {pct(w / n)} | "
                f"{pct((w + d) / n)} [{pct(lo)}; {pct(hi)}] | {float(r['avg_move_s']):.3f} |")
    lines += ["", f"Nguồn: {source}", ""]
    return "\n".join(lines)


def rollout_table(random_rows: List[Dict[str, object]], heuristic_rows: List[Dict[str, object]],
                  source: str) -> str:
    """Bảng 6: mỗi dòng một iteration; random | heuristic | Δ không thua (điểm %)."""
    by_it = {r["iterations"]: r for r in random_rows}
    lines = ["| Iteration | Random W/D/L | Random không thua | Random s/nước | "
             "Heuristic W/D/L | Heuristic không thua | Heuristic s/nước | Δ không thua (điểm %) |",
             "|---|---|---|---|---|---|---|---|"]
    for h in sorted(heuristic_rows, key=lambda r: r["iterations"]):
        r = by_it.get(h["iterations"])
        if r is None:
            raise ValueError(f"Thiếu dòng random cho iteration {h['iterations']}")
        nl_r = (r["W"] + r["D"]) / r["games"]
        nl_h = (h["W"] + h["D"]) / h["games"]
        lines.append(
            f"| {h['iterations']} | {r['W']}/{r['D']}/{r['L']} | {pct(nl_r)} | {float(r['avg_move_s']):.4f} | "
            f"{h['W']}/{h['D']}/{h['L']} | {pct(nl_h)} | {float(h['avg_move_s']):.4f} | "
            f"{100 * (nl_h - nl_r):+.1f} |")
    lines += ["", f"Nguồn: {source}", ""]
    return "\n".join(lines)


def toan_table(rows: List[Dict[str, object]], source: str) -> str:
    """Bảng 6b: heuristic vs random đối kháng trực tiếp trên bàn lớn (n = 10–20 < 50)."""
    lines = ["| Chế độ | Bàn | n | Iteration H / R | Ngân sách TG/nước | Heuristic W/D/L | Heuristic thắng | "
             "H s/nước | R s/nước |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mode = "cùng iteration" if r["mode"] == "equal_iter" else "cùng thời gian"
        budget = f"{float(r['time_budget_s']):.2f} s" if r.get("time_budget_s") not in ("", None) else "—"
        lines.append(
            f"| {mode} | {board_label(r)} | {r['games']} | {r['iter_heuristic']:g} / {r['iter_random']:g} | {budget} | "
            f"{r['heuristic_W']}/{r['D']}/{r['heuristic_L']} | {pct(r['heuristic_W'] / r['games'])} | "
            f"{r['heuristic_s_per_move']:.4f} | {r['random_s_per_move']:.4f} |")
    lines += ["", f"Nguồn: {source} (n < 50 – chỉ để tham khảo)", ""]
    return "\n".join(lines)


def load_root_stats(path: str) -> List[Dict[str, object]]:
    """CSV của `verify_mcts --root-stats --csv` (move,W,N,WN,uct). W là số thực (hoà tính 0,5)."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Chưa có số liệu: {path} – chạy python -m scripts.exp_root_stats trước.")
    with open(path, encoding="utf-8") as handle:
        return [{"move": r["move"], "W": float(r["W"]), "N": int(r["N"]), "WN": float(r["WN"]),
                 "uct": float(r["uct"])} for r in csv.DictReader(handle)]


def root_stats_table(rows: List[Dict[str, object]], source: str, top: Optional[int] = None) -> str:
    """Bảng 4: W, N, W/N, UCT của các nước con tại gốc; ★ = N lớn nhất, ◆ = W/N lớn nhất."""
    best_n = max(r["N"] for r in rows)
    best_wn = max(r["WN"] for r in rows)
    shown = sorted(rows, key=lambda r: (-r["N"], -r["WN"]))[:top]
    lines = ["| Nước | W | N | W/N | UCT | Ghi chú |", "|---|---|---|---|---|---|"]
    for r in shown:
        marks = " ".join(m for m, hit in (("★ N lớn nhất", r["N"] == best_n), ("◆ W/N lớn nhất", r["WN"] == best_wn)) if hit)
        lines.append(f"| {r['move']} | {r['W']:.1f} | {r['N']} | {r['WN']:.3f} | {r['uct']:.3f} | {marks} |")
    lines += ["", f"Nguồn: {source}", ""]
    return "\n".join(lines)


def n_vs_wn_table(rows: List[Dict[str, object]], source: str) -> str:
    """Bảng 5: chọn nước cuối theo N lớn nhất (max_n) và theo W/N lớn nhất (max_wn) ở từng mức iteration."""
    by_key = {(r["final_policy"], r["iterations"]): r for r in rows}
    lines = ["| Iteration | Theo N: W/D/L | Theo N: không thua | Theo W/N: W/D/L | Theo W/N: không thua | "
             "Δ không thua (W/N − N, điểm %) |",
             "|---|---|---|---|---|---|"]
    for it in sorted({r["iterations"] for r in rows}):
        n_row, wn_row = by_key.get(("max_n", it)), by_key.get(("max_wn", it))
        if n_row is None or wn_row is None:
            raise ValueError(f"Thiếu dòng max_n hoặc max_wn cho iteration {it}")
        nl_n = (n_row["W"] + n_row["D"]) / n_row["games"]
        nl_wn = (wn_row["W"] + wn_row["D"]) / wn_row["games"]
        lines.append(f"| {it} | {n_row['W']}/{n_row['D']}/{n_row['L']} | {pct(nl_n)} | "
                     f"{wn_row['W']}/{wn_row['D']}/{wn_row['L']} | {pct(nl_wn)} | {100 * (nl_wn - nl_n):+.1f} |")
    lines += ["", f"Nguồn: {source}", ""]
    return "\n".join(lines)


def build_bang4(main_path="data/root_stats_main.csv", other_path="data/root_stats_khac.csv") -> str:
    text = root_stats_table(load_root_stats(main_path), f"{main_path} – python -m scripts.exp_root_stats")
    if os.path.exists(other_path):
        text += ("\n**Ví dụ N lớn nhất ≠ W/N lớn nhất** (ngân sách nhỏ, cùng thế cờ):\n\n"
                 + root_stats_table(load_root_stats(other_path), f"{other_path} – python -m scripts.exp_root_stats"))
    return text


def build_bang5(path="data/n_vs_wn.csv") -> str:
    return n_vs_wn_table(load_csv(path), f"{path} – python -m scripts.exp_n_vs_wn")


def build_bang2(sources=BANG2_SOURCES) -> str:
    groups, used, missing = [], [], []
    for path, label, required in sources:
        if not os.path.exists(path) and not required:
            missing.append(path)
            continue
        groups.append((label, load_csv(path)))
        used.append(path)
    text = wdl_table(groups, ", ".join(used))
    if missing:
        print("Bỏ qua (chưa có số liệu):", *missing)
    return text


def build_bang6(random_path=BANG6_RANDOM, heuristic_path=BANG6_HEURISTIC, toan_path=BANG6_TOAN) -> str:
    main = rollout_table(load_csv(random_path), load_csv(heuristic_path),
                         f"{random_path}, {heuristic_path} – python -m scripts.exp_rollout")
    extra = toan_table(load_csv(toan_path), toan_path)
    return main + "\n**Bảng 6b.** Đối kháng trực tiếp heuristic vs random trên bàn lớn (số liệu báo cáo rollout của nhóm).\n\n" + extra


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover
        pass
    parser = argparse.ArgumentParser(description="Sinh Bảng 2, 4, 5, 6 từ CSV")
    parser.add_argument("table", choices=["bang2", "bang4", "bang5", "bang6"])
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    builders = {"bang2": build_bang2, "bang4": build_bang4, "bang5": build_bang5, "bang6": build_bang6}
    text = builders[args.table]()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)
    print(f"Đã ghi {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
