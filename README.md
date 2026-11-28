# Bài 2 – Báo cáo BTL Trí tuệ nhân tạo 2026–2027 (INT3401)

**Bài 2 (Bonus): Các bài toán thực tế có thể giải quyết bằng AI.** Báo cáo theo dàn ý của đề:
- Tóm tắt (≤ 200 từ)
- 1. Giới thiệu
- 2. Phát biểu bài toán
- 3. Phương pháp
- 4. Thiết lập thực nghiệm
- 5. Kết quả
- 6. Thảo luận

Đối tượng là trò chơi Tic-Tac-Toe / k-quân-thẳng-hàng của Bài 1, giải bằng:
- Minimax + cắt tỉa Alpha-Beta;
- MCTS-UCT;
- rollout ngẫu nhiên và rollout heuristic.

Repo này chứa code thực nghiệm, số liệu, hình, bảng và phần viết của báo cáo. Ngôn ngữ: **Python** (thư viện chuẩn + matplotlib); kiểm thử bằng `unittest`.

## 1. Cấu trúc

```
tictactoe/   Code game/AI của Bài 1 (bản chụp TicTacToe_AI@e0a9b48, giữ nguyên – xem tictactoe/SNAPSHOT.md)
tools/       Công cụ của Bài 2: plots.py (đồ thị iteration – tỷ lệ, bảng c × iteration),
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
python -m unittest discover -s tools -p "test_*.py" -t .       # công cụ Bài 2
python -m unittest discover -s scripts -p "test_*.py" -t .     # script số liệu
```

## 4. Tái lập số liệu

Mọi số liệu trong báo cáo sinh từ các lệnh dưới đây, chạy từ gốc repo. Code dùng là `TicTacToe_AI@e0a9b48`. Mọi lệnh dùng seed 1 (ván thứ i dùng seed 1 + i), trừ benchmark rollout (seed 100) và bảng W, N, W/N tại gốc (seed 7). Ngân sách tính theo số iteration.

Mọi script có hai cờ:
- `--quick`: chạy rất ít ván để thử, ghi vào `_quick/`;
- `--dry-run`: chỉ in lệnh, không chạy.

| Script | Sinh ra | Dùng cho |
|---|---|---|
| `kien_k1_sweep` | `data/kien_sweep_c*.csv` | Quét c ∈ {0.5, 1.0, 1.4, 2.0} × iteration ∈ {100 … 5000}, 3×3 vs Minimax, 50 ván/ô |
| `kien_k1_plot` | `figures/hinh1_c_iteration.*`, `tables/bang3_c_iteration.md` | Hình 1, Bảng 3 |
| `kien_k3_nodes` | `data/kien_nodes.csv`, `tables/bang1_nodes.md` | Bảng 1: số nút Minimax vs Alpha-Beta |
| `kien_k4_root_stats` | `data/kien_root_stats_*.csv` | Bảng 4: W, N, W/N tại nút gốc |
| `kien_k4_n_vs_wn` | `data/kien_n_vs_wn.csv` | Bảng 5: chọn nước theo N và theo W/N |
| `son_s1_mcts` | `data/son_mcts_*.csv` | Bảng 2: thắng/hoà/thua của MCTS (3×3 và bàn 5 quân) |
| `son_s2_rollout` | `data/son_rollout.csv` | Bảng 6: rollout ngẫu nhiên vs heuristic |

Ví dụ:

```powershell
python -m scripts.kien_k1_sweep --dry-run    # xem lệnh
python -m scripts.kien_k1_sweep              # chạy thật
```
