"""Test các script số liệu: chỉ kiểm dòng lệnh được dựng đúng (không chạy thật). Chạy:
    python -m unittest discover -s scripts -p "test_*.py" -t .
"""

import io
import unittest
from contextlib import redirect_stdout

from scripts import (kien_k1_plot, kien_k1_sweep, kien_k3_nodes, kien_k4_n_vs_wn, kien_k4_root_stats,
                     son_s1_mcts, son_s2_rollout)


def arg_after(cmd, flag):
    return cmd[cmd.index(flag) + 1]


class SweepTests(unittest.TestCase):
    def test_four_c_values_50_games_vs_minimax(self):
        """EX-AC2.1: đủ 4 giá trị c của đề, mỗi ô 50 ván, đối thủ cố định."""
        cmds = kien_k1_sweep.build_commands(False)
        self.assertEqual([arg_after(c, "--c") for c in cmds], ["0.5", "1.0", "1.4", "2.0"])
        for cmd in cmds:
            self.assertEqual(arg_after(cmd, "--games"), "50")
            self.assertEqual(arg_after(cmd, "--opponent"), "minimax")
            i = cmd.index("--threshold")
            self.assertEqual(cmd[i + 1:i + 7], ["100", "200", "500", "1000", "2000", "5000"])
            self.assertTrue(arg_after(cmd, "--csv").startswith("data/kien_sweep_c"))

    def test_quick_writes_to_quick_dir(self):
        for cmd in kien_k1_sweep.build_commands(True):
            self.assertTrue(arg_after(cmd, "--csv").startswith("_quick/data/"))


class OtherScriptTests(unittest.TestCase):
    def test_plot_reads_sweep_csvs(self):
        (cmd,) = kien_k1_plot.build_commands(False)
        self.assertIn("tools.plots", cmd)
        self.assertIn("data/kien_sweep_c*.csv", cmd)
        self.assertEqual(arg_after(cmd, "--metric"), "no_loss_rate")

    def test_nodes_outputs(self):
        (cmd,) = kien_k3_nodes.build_commands(False)
        self.assertIn("tools.count_nodes", cmd)
        self.assertNotIn("--positions", cmd)  # chạy thật: đủ 6 thế
        self.assertEqual(arg_after(cmd, "--csv"), "data/kien_nodes.csv")

    def test_root_stats_main_command(self):
        main_cmd = kien_k4_root_stats.build_commands(False)[0]
        self.assertIn("--root-stats", main_cmd)
        self.assertEqual(arg_after(main_cmd, "--iterations"), "1000")
        self.assertEqual(arg_after(main_cmd, "--moves"), "1,1")

    def test_n_vs_wn_both_policies(self):
        (cmd,) = kien_k4_n_vs_wn.build_commands(False)
        self.assertEqual(arg_after(cmd, "--final-policy"), "both")
        self.assertEqual(arg_after(cmd, "--games"), "50")

    def test_son_scripts(self):
        a, b = son_s1_mcts.build_commands(False)
        self.assertEqual(arg_after(a, "--iterations"), "5000")
        self.assertEqual((arg_after(b, "--board"), arg_after(b, "--k")), ("9", "5"))
        (r,) = son_s2_rollout.build_commands(False)
        self.assertEqual(arg_after(r, "--games"), "50")

    def test_dry_run_prints_without_running(self):
        for module in (kien_k1_sweep, kien_k1_plot, kien_k3_nodes, kien_k4_n_vs_wn, kien_k4_root_stats,
                       son_s1_mcts, son_s2_rollout):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(module.main(["--dry-run"]), 0)
            self.assertIn("python -m", buf.getvalue(), module.__name__)


if __name__ == "__main__":
    unittest.main()
