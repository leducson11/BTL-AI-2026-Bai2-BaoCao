"""K4 (Kiên) – Bảng 5: chơi thật bằng hai chính sách chọn nước (theo N và theo W/N) – MC-AC3.2.

3×3 vs MinimaxAI, 50 ván mỗi mức, iteration ∈ {50, 100, 200}, seed 1. ~5–10 phút.

    python -m scripts.kien_k4_n_vs_wn            # → data/kien_n_vs_wn.csv
    python -m scripts.kien_k4_n_vs_wn --quick
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    iterations = ("20",) if quick else ("50", "100", "200")
    games = "2" if quick else "50"
    return [py("-m", "tictactoe.verify_mcts", "--final-policy", "both", "--threshold", *iterations,
               "--games", games, "--opponent", "minimax", "--seed", "1",
               "--csv", f"{base(quick)}data/kien_n_vs_wn.csv")]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv)


if __name__ == "__main__":
    sys.exit(main())
