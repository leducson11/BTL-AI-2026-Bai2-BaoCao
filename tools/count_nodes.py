"""Bảng 1 – Số nút Minimax thuần vs Alpha-Beta (MA-F5, RE-AC3.1).

KHUNG cho Kiên: các phần đánh dấu "VIẾT SẴN" đã chạy được; ba hàm `measure`, `run`, `to_markdown`
đang `raise NotImplementedError` – điền thân hàm cho tới khi `tools/test_count_nodes.py` pass.

Chạy (từ gốc repo Bai2):
    python -m tools.count_nodes --csv data/kien_nodes.csv --md tables/bang1_nodes.md
    python -m tools.count_nodes --positions 3x3_C 5x5 --csv _quick/nodes.csv     # thử nhanh

Ghi chú đo được (28/11/2026, máy của Sơn): `3x3_rong` Minimax thuần = 549 945 nút nhưng mất ~77 s;
toàn bộ bảng ~ 1,5–2 phút. Mọi thế đã kiểm: bên đi KHÔNG có nước thắng/chặn ngay ở gốc (nếu có,
MinimaxAI trả nước luôn và đếm 0 nút).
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

# ----------------------------------------------------------------- VIẾT SẴN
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
    """VIẾT SẴN. Dựng thế cờ theo tên trong POSITIONS (X đi trước, luân phiên)."""
    spec = POSITIONS[name]
    game = TicTacToeGame(board_size=int(spec["board"]), win_length=int(spec["k"]))
    for move in spec["moves"]:
        if not game.make_move(move):
            raise ValueError(f"Nước {move} không hợp lệ trong thế {name}")
    return game


def depth_label(depth: Optional[int]) -> str:
    """VIẾT SẴN. None → 'full'."""
    return "full" if depth is None else str(depth)


# ----------------------------------------------------------------- KIÊN VIẾT
def measure(game: TicTacToeGame, depth: Optional[int], alpha_beta: bool) -> Dict[str, object]:
    """Đo một lần tìm kiếm. Trả dict có đúng các khoá: nodes, pruned, time_s, best_move.

    Gợi ý:
      1. ai = MinimaxAI(depth=depth, alpha_beta=alpha_beta)
      2. t = time.perf_counter(); move = ai.get_move(game.copy()); dt = time.perf_counter() - t
         (dùng game.copy() để KHÔNG sửa thế cờ gốc)
      3. stats = ai.last_stats  →  nodes = stats["nodes"], pruned = stats["pruned"]
      4. Nếu nodes == 0 → raise RuntimeError (thế có nước thắng/chặn ngay, không đo được).
      5. return {"nodes": ..., "pruned": ..., "time_s": round(dt, 4), "best_move": move}
    """
    raise NotImplementedError("TODO Kiên: measure()")


def run(names: Optional[Sequence[str]] = None) -> List[Dict[str, object]]:
    """Chạy mọi (thế, độ sâu) trong `names` (mặc định: tất cả POSITIONS, đúng thứ tự khai báo).

    Mỗi (thế, độ sâu) sinh ĐÚNG 2 dòng theo thứ tự: algo="minimax" rồi algo="alphabeta".
    Mỗi dòng là dict có đủ khoá CSV_COLUMNS:
      position, board, k, depth (dùng depth_label), algo, nodes, pruned, time_s, best_move (chuỗi "(r, c)"),
      reduction_pct: chỉ ở dòng alphabeta = round(100 * (1 - nodes_AB / nodes_MM), 1); dòng minimax để "",
      same_move:     chỉ ở dòng alphabeta = (best_move_AB == best_move_MM); dòng minimax để "".
    In tiến độ ra màn hình (print) vì 3x3_rong thuần mất ~77 s.
    """
    raise NotImplementedError("TODO Kiên: run()")


def to_markdown(rows: Sequence[Dict[str, object]]) -> str:
    """Bảng Markdown cho báo cáo – MỘT dòng cho mỗi (thế, độ sâu), ghép dòng minimax + alphabeta.

    Tiêu đề cột đúng thứ tự:
      | Thế cờ | Bàn | Độ sâu | Nút Minimax | Nút Alpha-Beta | Giảm (%) | t Minimax (s) | t Alpha-Beta (s) | Cùng nước? |
    Bàn ghi dạng "3×3, k=3". Số nút có dấu cách nghìn kiểu "549 945" (gợi ý: f"{n:,}".replace(",", " ")).
    Cuối bảng thêm một dòng trống rồi: "Nguồn: data/kien_nodes.csv – python -m tools.count_nodes".
    """
    raise NotImplementedError("TODO Kiên: to_markdown()")


# ----------------------------------------------------------------- VIẾT SẴN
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
    parser.add_argument("--csv", default="data/kien_nodes.csv")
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
