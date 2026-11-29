# Báo cáo Bài 1 – BTL Trí tuệ nhân tạo 2026–2027 (INT3401)

**Bài 1 (bắt buộc): trò chơi Tic-Tac-Toe với Minimax + Alpha-Beta và MCTS-UCT.** Báo cáo theo dàn ý trong đề:
- Tóm tắt (≤ 200 từ)
- 1. Giới thiệu
- 2. Phát biểu bài toán
- 3. Phương pháp
- 4. Thiết lập thực nghiệm
- 5. Kết quả
- 6. Thảo luận

Đối tượng là trò chơi Tic-Tac-Toe / k-quân-thẳng-hàng, giải bằng:
- Minimax + cắt tỉa Alpha-Beta;
- MCTS-UCT;
- rollout ngẫu nhiên và rollout heuristic.

Repo này chứa code thực nghiệm, số liệu, hình, bảng và phần viết của báo cáo. Ngôn ngữ: **Python** (thư viện chuẩn + matplotlib); kiểm thử bằng `unittest`.

## 1. Cấu trúc

```
tictactoe/   Code game/AI của Bài 1 (bản chụp TicTacToe_AI@e0a9b48, giữ nguyên – xem tictactoe/SNAPSHOT.md)
tools/       Công cụ của báo cáo: plots.py (đồ thị iteration – tỷ lệ, bảng c × iteration),
             count_nodes.py (bảng số nút Minimax vs Alpha-Beta) + test
scripts/     Script sinh số liệu: python -m scripts.<tên> [--quick] [--dry-run]
data/        Số liệu CSV
figures/     Hình
tables/      Bảng Markdown sinh tự động từ CSV
report/      Phần viết của báo cáo
```

## 2. Cài đặt

Cần Python ≥ 3.11.

```powershell
python -m pip install -r requirements.txt
$env:PYTHONUTF8 = "1"        # Windows: tránh lỗi in tiếng Việt ra console cp1252
```

## 3. Kiểm thử

```powershell
python -m unittest discover -s tictactoe -p "test_*.py" -t .   # code game/AI (~2 phút, gồm test GUI)
python -m unittest discover -s tools -p "test_*.py" -t .       # công cụ của báo cáo
python -m unittest discover -s scripts -p "test_*.py" -t .     # script số liệu
```

## 4. Tái lập số liệu

Mọi số liệu trong báo cáo sinh từ các lệnh dưới đây, chạy từ gốc repo. Code dùng là `TicTacToe_AI@e0a9b48`. Mọi lệnh dùng seed 1 (ván thứ i dùng seed 1 + i), trừ benchmark rollout (seed 100) và bảng W, N, W/N tại gốc (seed 7). Ngân sách tính theo số iteration.

Mọi script có hai cờ:
- `--quick`: chạy rất ít ván để thử, ghi vào `_quick/`;
- `--dry-run`: chỉ in lệnh, không chạy.

| Script | Sinh ra | Dùng cho |
|---|---|---|
| `exp_c_sweep` | `data/sweep_c*.csv` | Quét c ∈ {0.5, 1.0, 1.4, 2.0} × iteration ∈ {100 … 5000}, 3×3 vs Minimax, 50 ván/ô |
| `exp_c_plot` | `figures/hinh1_c_iteration.*`, `tables/bang3_c_iteration.md` | Hình 1, Bảng 3 |
| `exp_nodes` | `data/nodes.csv`, `tables/bang1_nodes.md` | Bảng 1: số nút Minimax vs Alpha-Beta |
| `exp_root_stats` | `data/root_stats_*.csv` | Bảng 4: W, N, W/N tại nút gốc |
| `exp_n_vs_wn` | `data/n_vs_wn.csv` | Bảng 5: chọn nước theo N và theo W/N |
| `exp_mcts_wdl` | `data/mcts_*.csv` | Bảng 2: thắng/hoà/thua của MCTS (3×3 và bàn 5 quân) |
| `exp_rollout` | `data/rollout_random.csv`, `data/rollout_heuristic.csv` | Bảng 6: rollout ngẫu nhiên vs heuristic, cùng đối thủ Minimax trên 3×3, iteration {50, 100, 200, 500}, 50 ván/mức |

Ví dụ:

```powershell
python -m scripts.exp_c_sweep --dry-run    # xem lệnh
python -m scripts.exp_c_sweep              # chạy thật
```

Số liệu không sinh bởi script trong repo:
- **`data/old_*.csv`, `data/old_exhaustive.txt`:** MCTS thuần (chưa có ưu tiên thắng/chặn ở gốc), đo bằng `verify_mcts.py` ở commit `be5ebf8` của repo Bài 1, các lệnh `--threshold 100 200 500 1000 2000 5000 --opponent perfect`, `--opponent random`, `--opponent self`, `--board 15 --k 5 --iterations 100`, `--exhaustive`, seed 1.
- **`data/rollout_toan_n20.csv`:** gõ lại từ báo cáo rollout của repo Bài 1 (`benchmark_rollout.py --games 20 --seed 100`). Mỗi cấu hình 10–20 ván nên chỉ dùng để tham khảo.

## 5. Sinh bảng và báo cáo

```powershell
python -m tools.tables bang2 --out tables/bang2_mcts_wdl.md     # Bảng 2 từ data/mcts_*.csv, data/old_*.csv
python -m tools.tables bang6 --out tables/bang6_rollout.md      # Bảng 6 (+ 6b tham khảo)
python -m tools.build_report                                    # ghép report/parts/*.md → report/BaoCao.md + report/BaoCao.docx
```

`build_report` đọc danh sách thành viên ở `report/thanh_vien.txt` (mỗi dòng một người) để in trang bìa. Lệnh cũng cảnh báo nếu Tóm tắt vượt 200 âm tiết, còn chỗ trống chưa điền hoặc thiếu hình.
