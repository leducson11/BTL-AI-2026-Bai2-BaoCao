"""Test cho tools/tables.py (Bảng 2, Bảng 6). Chạy: python -m unittest tools.test_tables"""

import csv
import os
import tempfile
import unittest

from tools import tables

COLUMNS = ["board", "k", "opponent", "iterations", "c", "rollout", "final_policy", "games",
           "W", "D", "L", "win_rate", "no_loss_rate", "avg_move_s", "seed"]


def row(iterations, w, d, l, opponent="minimax", board=3, k=3, s=0.01):
    n = w + d + l
    return {"board": board, "k": k, "opponent": opponent, "iterations": iterations, "c": 1.4,
            "rollout": "random", "final_policy": "max_n", "games": n, "W": w, "D": d, "L": l,
            "win_rate": w / n, "no_loss_rate": (w + d) / n, "avg_move_s": s, "seed": 1}


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def data_lines(text):
    return [l for l in text.splitlines() if l.startswith("|")][2:]


class WilsonTests(unittest.TestCase):
    def test_half_and_edges(self):
        lo, hi = tables.wilson(25, 50)
        self.assertAlmostEqual(lo, 0.366, delta=1e-3)
        self.assertAlmostEqual(hi, 0.634, delta=1e-3)
        self.assertEqual(tables.wilson(50, 50)[1], 1.0)


class LoadTests(unittest.TestCase):
    def test_types_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.csv")
            write_csv(path, [row(100, 0, 46, 4)])
            (r,) = tables.load_csv(path)
            self.assertEqual((r["W"], r["D"], r["L"], r["iterations"]), (0, 46, 4, 100))
            self.assertIsInstance(r["avg_move_s"], float)
            with self.assertRaises(FileNotFoundError) as ctx:
                tables.load_csv(os.path.join(tmp, "khong_co.csv"))
            self.assertIn("scripts/", str(ctx.exception))


class Bang2Tests(unittest.TestCase):
    def test_columns_and_values(self):
        text = tables.wdl_table([("Cấu hình A", [row(5000, 0, 50, 0)]),
                                 ("Cấu hình B", [row(100, 48, 2, 0, opponent="random")])], "data/x.csv")
        header = [c.strip() for c in text.splitlines()[0].strip("|").split("|")]
        self.assertEqual(header[:9], ["Cấu hình", "Bàn", "Đối thủ", "Iteration", "n", "W", "D", "L", "Tỷ lệ thắng"])
        lines = data_lines(text)
        self.assertEqual(len(lines), 2)
        self.assertIn("| 0 | 50 | 0 |", lines[0])
        self.assertIn("100.0%", lines[0])          # không thua 50/50
        self.assertIn("Ngẫu nhiên", lines[1])
        self.assertIn("96.0%", lines[1])           # thắng 48/50
        self.assertIn("Nguồn: data/x.csv", text)

    def test_minimax_is_optimal_only_on_3x3(self):
        text = tables.wdl_table([("A", [row(5000, 0, 50, 0), row(200, 0, 0, 50, board=9, k=5)])], "src")
        first, second = data_lines(text)
        self.assertIn("Minimax (tối ưu)", first)
        self.assertIn("Minimax (độ sâu 3)", second)

    def test_optional_source_skipped_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            have = os.path.join(tmp, "have.csv")
            write_csv(have, [row(5000, 0, 50, 0)])
            text = tables.build_bang2([(have, "A", True), (os.path.join(tmp, "missing.csv"), "B", False)])
        self.assertEqual(len(data_lines(text)), 1)

    def test_required_source_missing_raises(self):
        with self.assertRaises(FileNotFoundError):
            tables.build_bang2([("khong_co_file.csv", "A", True)])


class Bang6Tests(unittest.TestCase):
    def test_delta_no_loss(self):
        text = tables.rollout_table([row(50, 0, 40, 10), row(100, 0, 45, 5)],
                                    [row(100, 0, 50, 0), row(50, 0, 46, 4)], "src")
        lines = data_lines(text)
        self.assertTrue(lines[0].startswith("| 50 |"))   # sắp theo iteration
        self.assertIn("+12.0", lines[0])                 # 92% − 80%
        self.assertIn("+10.0", lines[1])                 # 100% − 90%
        self.assertIn("Nguồn: src", text)

    def test_missing_random_row_raises(self):
        with self.assertRaises(ValueError):
            tables.rollout_table([row(50, 0, 50, 0)], [row(100, 0, 50, 0)], "src")

    def test_toan_table_marks_small_sample(self):
        rows = tables.load_csv(os.path.join(os.path.dirname(__file__), "..", "data", "rollout_toan_n20.csv"))
        text = tables.toan_table(rows, "data/rollout_toan_n20.csv")
        self.assertEqual(len(data_lines(text)), len(rows))
        self.assertIn("n < 50", text)
        self.assertIn("cùng thời gian", text)


class Bang4Tests(unittest.TestCase):
    ROWS = [{"move": "(0, 0)", "W": 405.5, "N": 700, "WN": 0.579, "uct": 0.718},
            {"move": "(2, 0)", "W": 3.0, "N": 3, "WN": 1.0, "uct": 1.9},
            {"move": "(1, 0)", "W": 19.5, "N": 71, "WN": 0.275, "uct": 0.711}]

    def test_marks_max_n_and_max_wn_and_sorts_by_n(self):
        lines = data_lines(tables.root_stats_table(self.ROWS, "src"))
        self.assertTrue(lines[0].startswith("| (0, 0) | 405.5 | 700 |"))   # W giữ phần lẻ 0,5
        self.assertIn("★ N lớn nhất", lines[0])
        self.assertIn("◆ W/N lớn nhất", lines[2])                       # N = 3 nhưng W/N = 1.0
        self.assertNotIn("◆", lines[0])

    def test_load_root_stats_keeps_half_points(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "r.csv")
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=["move", "W", "N", "WN", "uct"])
                writer.writeheader()
                writer.writerow(self.ROWS[0])
            (r,) = tables.load_root_stats(path)
        self.assertEqual((r["W"], r["N"]), (405.5, 700))


class Bang5Tests(unittest.TestCase):
    def test_policies_side_by_side_with_delta(self):
        rows = []
        for policy, losses in (("max_n", 4), ("max_wn", 10)):
            r = row(100, 0, 50 - losses, losses)
            r["final_policy"] = policy
            rows.append(r)
        (line,) = data_lines(tables.n_vs_wn_table(rows, "src"))
        self.assertIn("| 0/46/4 | 92.0% | 0/40/10 | 80.0% | -12.0 |", line)

    def test_missing_policy_raises(self):
        r = row(100, 0, 50, 0)
        r["final_policy"] = "max_n"
        with self.assertRaises(ValueError):
            tables.n_vs_wn_table([r], "src")


if __name__ == "__main__":
    unittest.main()
