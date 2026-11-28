"""S1 (Sơn) – số liệu Bảng 2: W/D/L của MCTS (3×3 và bàn 5 quân) vs MinimaxAI.

Hai lệnh chạy song song:
  - 3×3 vs MinimaxAI, 5000 iteration, 50 ván         → data/son_mcts_3x3_minimax_5000.csv   (~5–10 phút)
  - 9×9, k = 5 vs MinimaxAI, 200 iteration, 50 ván   → data/son_mcts_board9_minimax.csv     (CHẬM: MinimaxAI
    tự chọn độ sâu 3 trên 9×9; thử --quick 2 ván mất ~70 s → 50 ván ước 30–60 phút)
(nếu lệnh 9×9 chưa xong khi cần viết: dừng, dùng số 15×15 vs Random đã có ở results/mcts_item2/)

    python -m scripts.son_s1_mcts
    python -m scripts.son_s1_mcts --quick
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    b = base(quick)
    games = "2" if quick else "50"
    return [
        py("-m", "tictactoe.verify_mcts", "--iterations", "50" if quick else "5000", "--games", games,
           "--opponent", "minimax", "--seed", "1", "--csv", f"{b}data/son_mcts_3x3_minimax_5000.csv"),
        py("-m", "tictactoe.verify_mcts", "--board", "9", "--k", "5", "--iterations", "20" if quick else "200",
           "--games", games, "--opponent", "minimax", "--seed", "1", "--csv", f"{b}data/son_mcts_board9_minimax.csv"),
    ]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv, parallel=2)


if __name__ == "__main__":
    sys.exit(main())
