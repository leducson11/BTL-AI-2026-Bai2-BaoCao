"""Bảng 4 (W, N, W/N tại gốc) + tìm ví dụ "N max ≠ W/N max" cho RQ4 (MC-F3, MC-F4).

Bước 1: thế X đã đi tâm, O đi (--moves "1,1"), 1000 iteration, seed 7 → data/root_stats_main.csv
Bước 2: thử seed 1..40 ở 60 iteration, dừng ở seed đầu tiên mà hai tiêu chí KHÁC nhau thật sự
        (nước có W/N lớn nhất có W/N cao hơn hẳn và N nhỏ hơn hẳn nước có N lớn nhất – không tính trường hợp
        hoà điểm), chạy lại seed đó kèm --csv → data/root_stats_khac.csv (nếu không tìm thấy: thử 30 iteration).

    python -m scripts.exp_root_stats
    python -m scripts.exp_root_stats --quick
"""

import re
import sys

from scripts._run import base, ensure_dirs, parser, py, run_one, show

MOVES = "1,1"


def main_command(quick: bool):
    return py("-m", "tictactoe.verify_mcts", "--root-stats", "--iterations", "200" if quick else "1000",
              "--seed", "7", "--moves", MOVES, "--top", "8", "--csv", f"{base(quick)}data/root_stats_main.csv")


def probe_command(seed: int, iterations: int, csv_path=None):
    cmd = py("-m", "tictactoe.verify_mcts", "--root-stats", "--iterations", str(iterations),
             "--seed", str(seed), "--moves", MOVES, "--top", "8")
    return cmd + (["--csv", csv_path] if csv_path else [])


def build_commands(quick: bool):
    """Các lệnh cố định (bước 1 và lệnh dò đầu tiên) – dùng cho --dry-run và test."""
    return [main_command(quick), probe_command(1, 60)]


ROW_RE = re.compile(r"^\s*(\(\d+, \d+\))\s+([\d.]+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s*$")


def parse_root_table(output: str):
    """Đọc bảng `Nước W N W/N UCT` mà verify_mcts --root-stats in ra → [(move, W, N, WN)]."""
    rows = []
    for line in output.splitlines():
        m = ROW_RE.match(line)
        if m:
            rows.append((m.group(1), float(m.group(2)), int(m.group(3)), float(m.group(4))))
    return rows


def clear_disagreement(rows) -> bool:
    """True nếu nước W/N lớn nhất có W/N > hẳn và N < hẳn nước N lớn nhất (bỏ qua hoà điểm/hoà lượt thăm)."""
    if not rows:
        return False
    by_n = max(rows, key=lambda r: r[2])
    by_wn = max(rows, key=lambda r: r[3])
    return by_wn[3] > by_n[3] and by_wn[2] < by_n[2]


def find_differing_seed(seeds, iterations_options):
    for iterations in iterations_options:
        for seed in seeds:
            out = run_one(probe_command(seed, iterations), capture=True).stdout or ""
            if clear_disagreement(parse_root_table(out)):
                return seed, iterations
    return None


def main(argv=None) -> int:
    args = parser(__doc__.splitlines()[0]).parse_args(argv)
    if args.dry_run:
        for cmd in build_commands(args.quick):
            print(show(cmd))
        return 0
    ensure_dirs(args.quick)
    code = run_one(main_command(args.quick)).returncode
    seeds = range(1, 6) if args.quick else range(1, 41)
    found = find_differing_seed(seeds, (60, 30))
    if found is None:
        print("Không tìm thấy seed nào mà N max ≠ W/N max – thử bàn rỗng: bỏ --moves hoặc tăng số seed.")
        return code or 1
    seed, iterations = found
    print(f"Tìm thấy: seed {seed}, {iterations} iteration → ghi CSV")
    csv_path = f"{base(args.quick)}data/root_stats_khac.csv"
    return max(code, run_one(probe_command(seed, iterations, csv_path)).returncode)


if __name__ == "__main__":
    sys.exit(main())
