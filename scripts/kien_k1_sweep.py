"""K1 (Kiên) – quét c × iteration cho Hình 1 + Bảng 3 (EX-F2, bối cảnh A).

3×3, k = 3, MCTS vs MinimaxAI (tối ưu), c ∈ {0.5, 1.0, 1.4, 2.0} × iteration ∈ {100, 200, 500, 1000, 2000, 5000},
50 ván mỗi ô, đổi lượt 25/25, seed 1. Chạy 4 tiến trình song song (mỗi c một tiến trình), ~15–30 phút.

    python -m scripts.kien_k1_sweep            # chạy thật → data/kien_sweep_c{c}.csv
    python -m scripts.kien_k1_sweep --quick    # thử nhanh → _quick/data/
"""

import sys

from scripts._run import base, main_for, py

C_VALUES = ("0.5", "1.0", "1.4", "2.0")
ITERATIONS = ("100", "200", "500", "1000", "2000", "5000")
GAMES = "50"


def build_commands(quick: bool):
    iterations = ("20", "50") if quick else ITERATIONS
    games = "2" if quick else GAMES
    return [py("-m", "tictactoe.verify_mcts", "--threshold", *iterations, "--c", c, "--games", games,
               "--opponent", "minimax", "--seed", "1", "--csv", f"{base(quick)}data/kien_sweep_c{c}.csv")
            for c in C_VALUES]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv, parallel=len(C_VALUES))


if __name__ == "__main__":
    sys.exit(main())
