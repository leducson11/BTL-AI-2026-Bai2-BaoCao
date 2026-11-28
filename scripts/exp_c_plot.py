"""Vẽ Hình 1 + sinh Bảng 3 từ CSV của exp_c_sweep (cần tools/plots.py đã cài đặt xong).

    python -m scripts.exp_c_plot            # → figures/hinh1_c_iteration.png/.pdf, tables/bang3_c_iteration.md
    python -m scripts.exp_c_plot --quick    # dùng _quick/data từ `exp_c_sweep --quick`
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    b = base(quick)
    return [py("-m", "tools.plots", f"{b}data/sweep_c*.csv", "--metric", "no_loss_rate",
               "--out", f"{b}figures/hinh1_c_iteration", "--table", f"{b}tables/bang3_c_iteration.md")]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv)


if __name__ == "__main__":
    sys.exit(main())
