"""Bảng 1 – Số nút Minimax thuần vs Alpha-Beta trên cùng thế cờ, cùng độ sâu (MA-F5, RE-AC3.1).

Chạy (từ gốc repo Bai2):
    python -m tools.count_nodes --csv data/nodes.csv --md tables/bang1_nodes.md
    python -m tools.count_nodes --positions 3x3_C 5x5 --csv _quick/nodes.csv     # thử nhanh

`3x3_rong` Minimax thuần duyệt 549 945 nút (~77 s); toàn bộ bảng ~ 1,5–2 phút. Mọi thế trong POSITIONS
đã được kiểm: bên đi KHÔNG có nước thắng/chặn ngay ở gốc (nếu có, MinimaxAI trả nước luôn và đếm 0 nút).
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from typing import Dict, List, Optional, Sequence

from tictactoe.game import TicTacToeGame
from tictactoe.minimax import MinimaxAI

# depth None = tìm trọn (MinimaxAI tự tìm hết cây khi bàn còn ít ô trống).
POSITIONS: Dict[str, Dict[str, object]] = {
    "3x3_rong": {"board": 3, "k": 3, "moves": [], "depths": [None]},
    "3x3_A": {"board": 3, "k": 3, "moves": [(1, 1)], "depths": [None]},
    "3x3_B": {"board": 3, "k": 3, "moves": [(0, 0), (1, 1)], "depths": [None]},
    "3x3_C": {"board": 3, "k": 3, "moves": [(1, 1), (0, 0), (2, 2)], "depths": [None]},
    "5x5": {"board": 5, "k": 5, "moves": [(2, 2), (2, 3), (3, 2), (1, 1)], "depths": [1, 2, 3]},
    "15x15": {"board": 15, "k": 5, "moves": [(7, 7), (7, 8), (8, 8), (6, 6)], "depths": [1, 2]},
}

CSV_COLUMNS = ["position", "board", "k", "depth", "algo", "nodes", "pruned", "time_s",
               "best_move", "reduction_pct", "same_move"]


def build_game(name: str) -> TicTacToeGame:
    """Dựng thế cờ theo tên trong POSITIONS (X đi trước, luân phiên)."""
    spec = POSITIONS[name]
    game = TicTacToeGame(board_size=int(spec["board"]), win_length=int(spec["k"]))
    for move in spec["moves"]:
        if not game.make_move(move):
            raise ValueError(f"Nước {move} không hợp lệ trong thế {name}")
    return game


def depth_label(depth: Optional[int]) -> str:
    """None → 'full' (tìm trọn cây)."""
    return "full" if depth is None else str(depth)


def measure(game: TicTacToeGame, depth: Optional[int], alpha_beta: bool) -> Dict[str, object]:
    """Một lần tìm kiếm trên bản sao của `game`; trả nodes, pruned, time_s, best_move."""
    ai = MinimaxAI(depth=depth, alpha_beta=alpha_beta)
    start = time.perf_counter()
    move = ai.get_move(game.copy())          # bản sao: không đụng thế cờ gốc
    elapsed = time.perf_counter() - start
    stats = ai.last_stats
    if stats["nodes"] == 0:
        raise RuntimeError("Thế cờ có nước thắng/chặn ngay ở gốc – MinimaxAI không tìm kiếm nên không đo được.")
    return {"nodes": stats["nodes"], "pruned": stats["pruned"], "time_s": round(elapsed, 4), "best_move": move}


def run(names: Optional[Sequence[str]] = None) -> List[Dict[str, object]]:
    """Mỗi (thế, độ sâu) sinh 2 dòng: minimax rồi alphabeta; dòng alphabeta có % giảm nút và cờ cùng nước."""
    rows: List[Dict[str, object]] = []
    for name in (names or list(POSITIONS)):
        spec = POSITIONS[name]
        for depth in spec["depths"]:
            game = build_game(name)
            result = {}
            for algo, pruning in (("minimax", False), ("alphabeta", True)):
                result[algo] = measure(game, depth, pruning)
                print(f"{name:9} độ sâu {depth_label(depth):4} {algo:9} {result[algo]['nodes']:>8} nút "
                      f"{result[algo]['time_s']:.2f} s", flush=True)
            mm, ab = result["minimax"], result["alphabeta"]
            for algo in ("minimax", "alphabeta"):
                r = result[algo]
                rows.append({
                    "position": name, "board": spec["board"], "k": spec["k"], "depth": depth_label(depth),
                    "algo": algo, "nodes": r["nodes"], "pruned": r["pruned"], "time_s": r["time_s"],
                    "best_move": str(r["best_move"]),
                    "reduction_pct": round(100 * (1 - ab["nodes"] / mm["nodes"]), 1) if algo == "alphabeta" else "",
                    "same_move": (ab["best_move"] == mm["best_move"]) if algo == "alphabeta" else "",
                })
    return rows


def _thousands(n: object) -> str:
    return f"{int(n):,}".replace(",", " ")


def to_markdown(rows: Sequence[Dict[str, object]]) -> str:
    """Bảng 1 dạng Markdown: một dòng cho mỗi (thế, độ sâu), ghép dòng minimax với dòng alphabeta."""
    lines = ["| Thế cờ | Bàn | Độ sâu | Nút Minimax | Nút Alpha-Beta | Giảm (%) | t Minimax (s) | "
             "t Alpha-Beta (s) | Cùng nước? |",
             "|---|---|---|---|---|---|---|---|---|"]
    for mm, ab in zip(rows[0::2], rows[1::2]):
        same = "có" if ab["same_move"] in (True, "True") else "không"
        lines.append(f"| {mm['position']} | {mm['board']}×{mm['board']}, k={mm['k']} | {mm['depth']} | "
                     f"{_thousands(mm['nodes'])} | {_thousands(ab['nodes'])} | {ab['reduction_pct']} | "
                     f"{mm['time_s']} | {ab['time_s']} | {same} |")
    lines += ["", "Nguồn: data/nodes.csv – python -m tools.count_nodes", ""]
    return "\n".join(lines)


def write_csv(rows: Sequence[Dict[str, object]], path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover
        pass
    parser = argparse.ArgumentParser(description="Bảng 1: số nút Minimax vs Alpha-Beta")
    parser.add_argument("--positions", nargs="+", choices=list(POSITIONS), default=None)
    parser.add_argument("--csv", default="data/nodes.csv")
    parser.add_argument("--md", default="tables/bang1_nodes.md")
    args = parser.parse_args(argv)

    start = time.perf_counter()
    rows = run(args.positions)
    write_csv(rows, args.csv)
    os.makedirs(os.path.dirname(os.path.abspath(args.md)), exist_ok=True)
    with open(args.md, "w", encoding="utf-8") as handle:
        handle.write(to_markdown(rows))
    print(f"Đã ghi {args.csv} và {args.md} ({time.perf_counter() - start:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
