"""Số liệu Bảng 6: rollout ngẫu nhiên vs heuristic, so với cùng một đối thủ cố định (RP-F4, RP-AC4.4).

3×3, k = 3, MCTS (c = 1.4) với rollout `random` và `heuristic` đấu MinimaxAI (tối ưu),
iteration ∈ {50, 100, 200, 500}, 50 ván mỗi mức, đổi lượt 25/25, seed 1. Hai lệnh chạy song song (~10–20 phút).

    python -m scripts.exp_rollout            # → data/rollout_random.csv, data/rollout_heuristic.csv
    python -m scripts.exp_rollout --quick    # thử nhanh → _quick/

Ghi chú: benchmark_rollout.py (đối kháng trực tiếp heuristic vs random trên 3×3…15×15) cần nhiều giờ
cho 50 ván/cấu hình nên không dùng làm số liệu chính; kết quả 10×10 (20 ván) của nó chỉ dẫn làm tham khảo.
"""

import sys

from scripts._run import base, main_for, py

ROLLOUTS = ("random", "heuristic")
ITERATIONS = ("50", "100", "200", "500")


def build_commands(quick: bool):
    iterations = ("20",) if quick else ITERATIONS
    games = "2" if quick else "50"
    return [py("-m", "tictactoe.verify_mcts", "--rollout", rollout, "--threshold", *iterations,
               "--games", games, "--opponent", "minimax", "--seed", "1",
               "--csv", f"{base(quick)}data/rollout_{rollout}.csv")
            for rollout in ROLLOUTS]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv, parallel=len(ROLLOUTS))


if __name__ == "__main__":
    sys.exit(main())
