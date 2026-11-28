"""K3 (Kiên) – Bảng 1 số nút Minimax vs Alpha-Beta (cần tools/count_nodes.py đã cài đặt xong).

    python -m scripts.kien_k3_nodes            # ~1,5–2 phút → data/kien_nodes.csv, tables/bang1_nodes.md
    python -m scripts.kien_k3_nodes --quick    # chỉ thế 3x3_C → _quick/
"""

import sys

from scripts._run import base, main_for, py


def build_commands(quick: bool):
    b = base(quick)
    extra = ["--positions", "3x3_C"] if quick else []
    return [py("-m", "tools.count_nodes", *extra, "--csv", f"{b}data/kien_nodes.csv",
               "--md", f"{b}tables/bang1_nodes.md")]


def main(argv=None) -> int:
    return main_for(__doc__.splitlines()[0], build_commands, argv)


if __name__ == "__main__":
    sys.exit(main())
