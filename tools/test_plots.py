"""Test viết sẵn cho tools/plots.py (EX-F3, EX-F4, RE-AC3.3).

Chạy:  python -m unittest tools.test_plots
Lúc mới nhận khung, đa số test lỗi NotImplementedError – điền code cho tới khi pass. Dùng dữ liệu giả, < 5 s.
"""

import csv
import importlib.util
import math
import os
import tempfile
import unittest

from tools import plots

HAS_MPL = importlib.util.find_spec("matplotlib") is not None
COLUMNS = ["board", "k", "opponent", "iterations", "c", "rollout", "final_policy", "games",
           "W", "D", "L", "win_rate", "no_loss_rate", "avg_move_s", "seed"]


def fake_rows(c_values=(0.5, 1.0, 1.4, 2.0), iterations=(100, 200, 500, 1000, 2000, 5000)):
    rows = []
    for i, c in enumerate(c_values):
        for j, it in enumerate(iterations):
            losses = max(0, 10 - 2 * j - i)
            rows.append({"board": 3, "k": 3, "opponent": "minimax", "iterations": it, "c": c,
                         "rollout": "random", "final_policy": "max_n", "games": 50,
                         "W": 0, "D": 50 - losses, "L": losses, "win_rate": 0.0,
                         "no_loss_rate": (50 - losses) / 50, "avg_move_s": 0.01, "seed": 1})
    return rows


class WilsonTests(unittest.TestCase):
    def test_half(self):
        """EX-AC3.1"""
        lo, hi = plots.wilson(25, 50)
        self.assertAlmostEqual(lo, 0.366, delta=1e-3)
        self.assertAlmostEqual(hi, 0.634, delta=1e-3)

    def test_edges(self):
        """EX-AC3.2"""
        lo, hi = plots.wilson(0, 50)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 0.071, delta=1e-3)
        lo, hi = plots.wilson(50, 50)
        self.assertAlmostEqual(lo, 0.929, delta=1e-3)
        self.assertEqual(hi, 1.0)

    def test_zero_games_is_nan(self):
        lo, hi = plots.wilson(0, 0)
        self.assertTrue(math.isnan(lo) and math.isnan(hi))


class MetricTests(unittest.TestCase):
    ROW = {"games": 50, "W": 0, "D": 46, "L": 4}

    def test_no_loss_uses_w_plus_d(self):
        """EX-AC3.3"""
        value, lo, hi = plots.metric_value(self.ROW, "no_loss_rate")
        self.assertAlmostEqual(value, 0.92)
        self.assertLess(lo, value)
        self.assertGreater(hi, value)

    def test_win_rate_and_score(self):
        self.assertAlmostEqual(plots.metric_value(self.ROW, "win_rate")[0], 0.0)
        self.assertAlmostEqual(plots.metric_value(self.ROW, "score")[0], 0.46)

    def test_unknown_metric_raises(self):
        with self.assertRaises(ValueError):
            plots.metric_value(self.ROW, "accuracy")


class LoadRowsTests(unittest.TestCase):
    def test_glob_and_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            for c in ("0.5", "1.4"):
                with open(os.path.join(tmp, f"kien_sweep_c{c}.csv"), "w", newline="", encoding="utf-8") as fh:
                    writer = csv.DictWriter(fh, fieldnames=COLUMNS)
                    writer.writeheader()
                    for row in fake_rows(c_values=(float(c),), iterations=(100, 200)):
                        writer.writerow(row)
            rows = plots.load_rows([os.path.join(tmp, "kien_sweep_c*.csv")])
        self.assertEqual(len(rows), 4)
        self.assertIsInstance(rows[0]["iterations"], int)
        self.assertIsInstance(rows[0]["c"], float)
        self.assertIsInstance(rows[0]["W"], int)
        self.assertEqual({r["c"] for r in rows}, {0.5, 1.4})

    def test_no_files_raises(self):
        with self.assertRaises(ValueError):
            plots.load_rows(["khong_co_file_nao_*.csv"])


class TableTests(unittest.TestCase):
    def test_one_column_per_c_one_row_per_iteration(self):
        text = plots.table_markdown(fake_rows(), "no_loss_rate")
        lines = [l for l in text.splitlines() if l.startswith("|")]
        header = [cell.strip() for cell in lines[0].strip("|").split("|")]
        self.assertEqual(header, ["Iteration", "c = 0.5", "c = 1", "c = 1.4", "c = 2"])
        self.assertEqual(len(lines), 2 + 6)
        self.assertIn("80.0% (40/50)", text)  # c = 0.5, iteration 100: 10 thua → 40/50
        self.assertIn("Nguồn:", text)


@unittest.skipUnless(HAS_MPL, "cần matplotlib: python -m pip install -r requirements.txt")
class FigureTests(unittest.TestCase):
    def test_four_lines_log_x(self):
        """EX-AC4.1/4.2"""
        fig, ax = plots.build_figure(fake_rows(), "no_loss_rate")
        _, labels = ax.get_legend_handles_labels()
        self.assertEqual(labels, ["c = 0.5", "c = 1", "c = 1.4", "c = 2"])
        self.assertEqual(ax.get_xscale(), "log")
        self.assertEqual(ax.get_xlabel(), "Số iteration")
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_writes_png_and_pdf(self):
        """EX-AC4.4"""
        with tempfile.TemporaryDirectory() as tmp:
            prefix = os.path.join(tmp, "sub", "hinh1")
            paths = plots.plot_c_iteration(fake_rows(), "no_loss_rate", prefix)
            self.assertEqual(sorted(os.path.splitext(p)[1] for p in paths), [".pdf", ".png"])
            for path in paths:
                self.assertTrue(os.path.getsize(path) > 0)


if __name__ == "__main__":
    unittest.main()
