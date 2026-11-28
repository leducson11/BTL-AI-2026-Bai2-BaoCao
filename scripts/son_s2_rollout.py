"""S2 (Sơn) – số liệu Bảng 6: rollout ngẫu nhiên vs heuristic (benchmark_rollout của mục 5).

    python -m scripts.son_s2_rollout            # 50 ván/cấu hình → data/son_rollout.csv (có thể lâu – chạy nền)
    python -m scripts.son_s2_rollout --quick    # 2 ván/cấu hình → _quick/ (vẫn chạy cả bàn lớn, vài phút)
Nếu không xong kịp: dùng số trong REPORT_HEURISTIC_ROLLOUT.md của repo nhóm (20 ván), ghi "n = 20 < 50".
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    return [py("-m", "tictactoe.benchmark_rollout", "--games", "2" if quick else "50", "--seed", "100",
               "--csv", f"{base(quick)}data/son_rollout.csv")]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv)


if __name__ == "__main__":
    sys.exit(main())
