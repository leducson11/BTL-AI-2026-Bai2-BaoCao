"""K2 (Kiên) – vẽ Hình 1 + sinh Bảng 3 từ CSV của K1 (cần tools/plots.py đã cài đặt xong).

    python -m scripts.kien_k1_plot            # → figures/hinh1_c_iteration.png/.pdf, tables/bang3_c_iteration.md
    python -m scripts.kien_k1_plot --quick    # dùng _quick/data từ `kien_k1_sweep --quick`
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    b = base(quick)
    return [py("-m", "tools.plots", f"{b}data/kien_sweep_c*.csv", "--metric", "no_loss_rate",
               "--out", f"{b}figures/hinh1_c_iteration", "--table", f"{b}tables/bang3_c_iteration.md")]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv)


if __name__ == "__main__":
    sys.exit(main())
