| Cấu hình | Bàn | Đối thủ | Iteration | n | W | D | L | Tỷ lệ thắng | Không thua (CI 95%) | s/nước |
|---|---|---|---|---|---|---|---|---|---|---|
| MCTS c = 1.4, ưu tiên gốc: bật (TicTacToe_AI@e0a9b48) | 3×3, k=3 | Minimax (tối ưu) | 5000 | 50 | 0 | 50 | 0 | 0.0% | 100.0% [92.9%; 100.0%] | 1.890 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 100 | 50 | 0 | 36 | 14 | 0.0% | 72.0% [58.3%; 82.5%] | 0.024 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 200 | 50 | 0 | 41 | 9 | 0.0% | 82.0% [69.2%; 90.2%] | 0.041 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 500 | 50 | 0 | 42 | 8 | 0.0% | 84.0% [71.5%; 91.7%] | 0.072 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 1000 | 50 | 0 | 49 | 1 | 0.0% | 98.0% [89.5%; 99.6%] | 0.169 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 2000 | 50 | 0 | 50 | 0 | 0.0% | 100.0% [92.9%; 100.0%] | 0.344 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Bộ giải tối ưu | 5000 | 50 | 0 | 50 | 0 | 0.0% | 100.0% [92.9%; 100.0%] | 0.681 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Ngẫu nhiên | 5000 | 50 | 48 | 2 | 0 | 96.0% | 100.0% [92.9%; 100.0%] | 0.880 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 3×3, k=3 | Chính nó | 5000 | 50 | 0 | 50 | 0 | 0.0% | 100.0% [92.9%; 100.0%] | 0.721 |
| MCTS c = 1.4, ưu tiên gốc: bật (TicTacToe_AI@e0a9b48) | 9×9, k=5 | Minimax (độ sâu 3) | 200 | 50 | 0 | 0 | 50 | 0.0% | 0.0% [0.0%; 7.1%] | 0.789 |
| MCTS thuần c = 1.4 (TicTacToe_AI@be5ebf8) | 15×15, k=5 | Ngẫu nhiên | 100 | 50 | 41 | 0 | 9 | 82.0% | 82.0% [69.2%; 90.2%] | 0.809 |

Nguồn: data/mcts_3x3_minimax_5000.csv, data/old_threshold_perfect.csv, data/old_random_5000.csv, data/old_self_5000.csv, data/mcts_board9_minimax.csv, data/old_board15_random_100.csv
