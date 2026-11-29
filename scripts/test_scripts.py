"""Test các script số liệu: chỉ kiểm dòng lệnh được dựng đúng (không chạy thật). Chạy:
    python -m unittest discover -s scripts -p "test_*.py" -t .
"""

import io
import unittest
from contextlib import redirect_stdout

from scripts import (exp_c_plot, exp_c_sweep, exp_nodes, exp_n_vs_wn, exp_root_stats,
                     exp_mcts_wdl, exp_rollout)


def arg_after(cmd, flag):
    return cmd[cmd.index(flag) + 1]


class SweepTests(unittest.TestCase):
    def test_four_c_values_50_games_vs_minimax(self):
        """EX-AC2.1: đủ 4 giá trị c của đề, mỗi ô 50 ván, đối thủ cố định."""
        cmds = exp_c_sweep.build_commands(False)
        self.assertEqual([arg_after(c, "--c") for c in cmds], ["0.5", "1.0", "1.4", "2.0"])
        for cmd in cmds:
            self.assertEqual(arg_after(cmd, "--games"), "50")
            self.assertEqual(arg_after(cmd, "--opponent"), "minimax")
            i = cmd.index("--threshold")
            self.assertEqual(cmd[i + 1:i + 7], ["100", "200", "500", "1000", "2000", "5000"])
            self.assertTrue(arg_after(cmd, "--csv").startswith("data/sweep_c"))

    def test_quick_writes_to_quick_dir(self):
        for cmd in exp_c_sweep.build_commands(True):
            self.assertTrue(arg_after(cmd, "--csv").startswith("_quick/data/"))


class OtherScriptTests(unittest.TestCase):
    def test_plot_reads_sweep_csvs(self):
        (cmd,) = exp_c_plot.build_commands(False)
        self.assertIn("tools.plots", cmd)
        self.assertIn("data/sweep_c*.csv", cmd)
        self.assertEqual(arg_after(cmd, "--metric"), "no_loss_rate")

    def test_nodes_outputs(self):
        (cmd,) = exp_nodes.build_commands(False)
        self.assertIn("tools.count_nodes", cmd)
        self.assertNotIn("--positions", cmd)  # chạy thật: đủ 6 thế
        self.assertEqual(arg_after(cmd, "--csv"), "data/nodes.csv")

    def test_root_stats_main_command(self):
        main_cmd = exp_root_stats.build_commands(False)[0]
        self.assertIn("--root-stats", main_cmd)
        self.assertEqual(arg_after(main_cmd, "--iterations"), "1000")
        self.assertEqual(arg_after(main_cmd, "--moves"), "1,1")

    def test_root_stats_disagreement_ignores_ties(self):
        tie = ("    Nước         W      N    W/N     UCT\n"
               "  (0, 2)       3.5     10  0.350   1.246\n"
               "  (0, 0)       3.5     10  0.350   1.246\n"
               "  (2, 0)       0.0      5  0.000   1.267\n")
        rows = exp_root_stats.parse_root_table(tie)
        self.assertEqual(rows[0], ("(0, 2)", 3.5, 10, 0.35))
        self.assertFalse(exp_root_stats.clear_disagreement(rows))      # chỉ hoà điểm → không tính
        clear = rows + [("(1, 0)", 3.0, 4, 0.75)]                       # W/N cao hơn hẳn, N nhỏ hơn hẳn
        self.assertTrue(exp_root_stats.clear_disagreement(clear))
        self.assertFalse(exp_root_stats.clear_disagreement([]))

    def test_n_vs_wn_both_policies(self):
        (cmd,) = exp_n_vs_wn.build_commands(False)
        self.assertEqual(arg_after(cmd, "--final-policy"), "both")
        self.assertEqual(arg_after(cmd, "--games"), "50")

    def test_mcts_and_rollout_scripts(self):
        a, b = exp_mcts_wdl.build_commands(False)
        self.assertEqual(arg_after(a, "--iterations"), "5000")
        self.assertEqual((arg_after(b, "--board"), arg_after(b, "--k")), ("9", "5"))

    def test_rollout_compares_both_policies_vs_fixed_opponent(self):
        """RP-AC4.4: cả hai rollout đấu cùng đối thủ cố định, cùng lưới iteration, 50 ván."""
        cmds = exp_rollout.build_commands(False)
        self.assertEqual([arg_after(c, "--rollout") for c in cmds], ["random", "heuristic"])
        for cmd in cmds:
            self.assertEqual(arg_after(cmd, "--games"), "50")
            self.assertEqual(arg_after(cmd, "--opponent"), "minimax")
            i = cmd.index("--threshold")
            self.assertEqual(cmd[i + 1:i + 5], ["50", "100", "200", "500"])
        self.assertEqual([arg_after(c, "--csv") for c in cmds],
                         ["data/rollout_random.csv", "data/rollout_heuristic.csv"])

    def test_dry_run_prints_without_running(self):
        for module in (exp_c_sweep, exp_c_plot, exp_nodes, exp_n_vs_wn, exp_root_stats,
                       exp_mcts_wdl, exp_rollout):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(module.main(["--dry-run"]), 0)
            self.assertIn("python -m", buf.getvalue(), module.__name__)


if __name__ == "__main__":
    unittest.main()
