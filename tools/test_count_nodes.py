"""Test viết sẵn cho tools/count_nodes.py (MA-F5, RE-AC3.1).

Chạy:  python -m unittest tools.test_count_nodes
Lúc mới nhận khung, các test dùng measure/run/to_markdown sẽ lỗi NotImplementedError – điền code cho tới khi pass.
Test chỉ dùng thế nhỏ (3x3_C, 5x5 độ sâu ≤ 2) để chạy < 5 s; số 1 172 / 164 đo từ MinimaxAI@e0a9b48.
"""

import csv
import os
import tempfile
import unittest
from unittest import mock

from tools import count_nodes as cn


class PositionsTests(unittest.TestCase):
    """Phần VIẾT SẴN – phải pass ngay từ đầu."""

    def test_build_game_known_positions(self):
        for name in cn.POSITIONS:
            game = cn.build_game(name)
            self.assertFalse(game.is_terminal(), name)

    def test_depth_label(self):
        self.assertEqual(cn.depth_label(None), "full")
        self.assertEqual(cn.depth_label(2), "2")


class MeasureTests(unittest.TestCase):
    def test_measure_keys(self):
        result = cn.measure(cn.build_game("3x3_C"), None, False)
        self.assertEqual(set(result), {"nodes", "pruned", "time_s", "best_move"})

    def test_plain_minimax_3x3_C_is_1172_nodes(self):
        """Mốc kiểm: Minimax thuần trên thế 3x3_C đếm đúng 1 172 nút."""
        self.assertEqual(cn.measure(cn.build_game("3x3_C"), None, False)["nodes"], 1172)

    def test_alphabeta_fewer_nodes_same_move(self):
        """MA-AC2.1/2.2: Alpha-Beta ít nút hơn và chọn cùng nước."""
        for name, depth in (("3x3_C", None), ("5x5", 2)):
            with self.subTest(name=name, depth=depth):
                game = cn.build_game(name)
                mm = cn.measure(game, depth, False)
                ab = cn.measure(game, depth, True)
                self.assertLess(ab["nodes"], mm["nodes"])
                self.assertEqual(ab["best_move"], mm["best_move"])
                self.assertEqual(mm["pruned"], 0)

    def test_measure_does_not_modify_game(self):
        game = cn.build_game("3x3_C")
        before = [row[:] for row in game.board]
        cn.measure(game, None, True)
        self.assertEqual(game.board, before)


class RunTests(unittest.TestCase):
    def test_two_rows_per_case_with_all_columns(self):
        rows = cn.run(["3x3_C"])
        self.assertEqual([r["algo"] for r in rows], ["minimax", "alphabeta"])
        for row in rows:
            self.assertEqual(set(row), set(cn.CSV_COLUMNS))
        self.assertEqual(rows[0]["depth"], "full")

    def test_reduction_and_same_move_only_on_alphabeta_row(self):
        mm, ab = cn.run(["3x3_C"])
        self.assertEqual(mm["reduction_pct"], "")
        self.assertAlmostEqual(float(ab["reduction_pct"]), round(100 * (1 - 164 / 1172), 1), places=1)
        self.assertIn(ab["same_move"], (True, "True"))

    def test_one_case_per_depth(self):
        # Tạm giới hạn độ sâu 5x5 còn [1, 2] để test nhanh (độ sâu 3 thuần mất ~3 s).
        with mock.patch.dict(cn.POSITIONS["5x5"], {"depths": [1, 2]}):
            rows = cn.run(["5x5"])  # 2 độ sâu × 2 thuật toán
        self.assertEqual(len(rows), 4)
        self.assertEqual([r["depth"] for r in rows[::2]], ["1", "2"])


class MarkdownTests(unittest.TestCase):
    def test_header_and_one_line_per_case(self):
        text = cn.to_markdown(cn.run(["3x3_C"]))
        lines = [l for l in text.splitlines() if l.startswith("|")]
        self.assertIn("Nút Minimax", lines[0])
        self.assertIn("Nút Alpha-Beta", lines[0])
        self.assertIn("Giảm (%)", lines[0])
        self.assertEqual(len(lines), 3)  # tiêu đề + gạch ngang + 1 dòng dữ liệu
        self.assertIn("1 172", text)
        self.assertIn("Nguồn:", text)


class MainTests(unittest.TestCase):
    def test_main_writes_csv_and_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = os.path.join(tmp, "nodes.csv")
            md_path = os.path.join(tmp, "nodes.md")
            self.assertEqual(cn.main(["--positions", "3x3_C", "--csv", csv_path, "--md", md_path]), 0)
            with open(csv_path, encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 2)
            self.assertEqual(list(rows[0]), cn.CSV_COLUMNS)
            self.assertTrue(os.path.getsize(md_path) > 0)


if __name__ == "__main__":
    unittest.main()
