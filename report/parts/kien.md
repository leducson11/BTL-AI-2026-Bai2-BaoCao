## 4. Thiết lập thực nghiệm

**Môi trường.** CPU Intel Core i7-6500U 2,50 GHz (2 nhân, 4 luồng), RAM 7,9 GB, Windows 10 Pro, Python 3.14.7, matplotlib 3.11.2 (chỉ dùng để vẽ hình). Code game/AI là bản chụp `TicTacToe_AI@e0a9b48` (thư mục `tictactoe/`), viết bằng Python thuần, không dùng GPU.

**Đối thủ.**
1. `MinimaxAI`: Minimax + cắt tỉa Alpha-Beta. Trên 3×3 tìm trọn cây nên là đối thủ tối ưu.
2. Đối thủ ngẫu nhiên.
3. Bộ giải `perfect`: negamax chính xác, chỉ dùng cho số liệu MCTS thuần cũ ở Bảng 2.
4. MCTS tự đấu.

**Cấu hình MCTS.**
- UCT với c ∈ {0,5; 1,0; 1,4; 2,0} và iteration ∈ {100, 200, 500, 1 000, 2 000, 5 000}.
- Rollout ngẫu nhiên; chọn nước cuối theo N lớn nhất, trừ Bảng 5 so sánh hai cách chọn.
- Trên 3×3 xét mọi ô trống; trên bàn lớn chỉ xét ô cách quân đã đặt ≤ 2.
- Luật ưu tiên thắng/chặn ngay ở gốc: **bật** (có từ commit `52de83a`).

**Độ đo.**
- Tỷ lệ thắng W/n và tỷ lệ không thua (W + D)/n, kèm khoảng tin cậy Wilson 95%.
- Số nút: số lần Minimax gọi đệ quy, đọc từ `last_stats` của `MinimaxAI`.
- Thời gian tìm kiếm.

**Giao thức.**
- Mỗi cấu hình chơi 50 ván, đổi lượt đi trước 25/25.
- Seed gốc 1; ván thứ i dùng seed 1 + i. Riêng Bảng 4 dùng seed 7.
- Ngân sách tính theo số iteration, không theo thời gian, để kết quả không phụ thuộc tốc độ máy.

**Giới hạn của thiết lập.**
- **Không thể thắng trên 3×3:** đối thủ tối ưu không bao giờ thua, nên độ đo chính là tỷ lệ không thua.
- **Khoảng tin cậy rộng:** với 50 ván, CI 95% của tỷ lệ không thua rộng 15–20 điểm % quanh mức 85–92% (ví dụ 46/50 = 92%: [81,2%; 96,8%]). Ngay cả 50/50 cũng chỉ cho cận dưới 92,9%.
- **Thời gian chỉ so sánh tương đối:** các thực nghiệm chạy song song (quét c dùng 4 tiến trình cùng lúc), nên thời gian đo được chỉ dùng để so sánh tương đối.

## 5. Kết quả

### 5.1. Số nút Minimax và Alpha-Beta

**Bảng 1.** Số nút duyệt của Minimax thuần và Minimax + Alpha-Beta trên cùng thế cờ, cùng độ sâu ("full" = tìm trọn cây). Các thế cờ:
- `3x3_rong`: bàn trống, X đi.
- `3x3_A`: X ở (1,1), O đi.
- `3x3_B`: X (0,0), O (1,1), X đi.
- `3x3_C`: X (1,1), O (0,0), X (2,2), O đi.
- `5x5` (k = 5) và `15x15` (k = 5): mỗi thế đã đi 4 nước quanh tâm.

Mọi thế đều được chọn sao cho bên đi không có nước thắng hoặc chặn ngay, để thuật toán phải tìm kiếm thật.

| Thế cờ | Bàn | Độ sâu | Nút Minimax | Nút Alpha-Beta | Giảm (%) | t Minimax (s) | t Alpha-Beta (s) | Cùng nước? |
|---|---|---|---|---|---|---|---|---|
| 3x3_rong | 3×3, k=3 | full | 549 945 | 3 325 | 99.4 | 94.2198 | 0.7211 | có |
| 3x3_A | 3×3, k=3 | full | 55 504 | 1 020 | 98.2 | 7.7125 | 0.2184 | có |
| 3x3_B | 3×3, k=3 | full | 7 331 | 250 | 96.6 | 0.9762 | 0.0509 | có |
| 3x3_C | 3×3, k=3 | full | 1 172 | 164 | 86.0 | 0.1366 | 0.0191 | có |
| 5x5 | 5×5, k=5 | 1 | 21 | 21 | 0.0 | 0.0152 | 0.0314 | có |
| 5x5 | 5×5, k=5 | 2 | 441 | 71 | 83.9 | 0.1998 | 0.0528 | có |
| 5x5 | 5×5, k=5 | 3 | 8 421 | 730 | 91.3 | 10.4484 | 0.6334 | có |
| 15x15 | 15×15, k=5 | 1 | 40 | 40 | 0.0 | 0.4189 | 0.3047 | có |
| 15x15 | 15×15, k=5 | 2 | 1 954 | 130 | 93.3 | 19.03 | 0.8981 | có |

Nguồn: `data/nodes.csv` – `python -m scripts.exp_nodes`

**Nhận xét.**
- **Cây 3×3 trọn vẹn:** Alpha-Beta giảm **99,4%** số nút (549 945 → 3 325). Thời gian giảm từ 94,2 s xuống 0,72 s.
- **Cây càng lớn, tỷ lệ giảm càng cao:** trên 3×3, tỷ lệ giảm là 86,0% → 96,6% → 98,2% → 99,4% khi đi từ thế 3 nước đã đi về bàn trống.
- **Theo độ sâu trên bàn 5 quân:**
  - Ở độ sâu 1, hai thuật toán duyệt như nhau (giảm 0%), vì cần ít nhất hai tầng mới có chỗ cắt.
  - Trên 5×5, độ sâu 2 giảm 83,9% và độ sâu 3 giảm 91,3%.
  - Trên 15×15, độ sâu 2 giảm 93,3% (1 954 → 130 nút).
- **Cùng nước đi:** ở cả 9 dòng, hai thuật toán chọn cùng một nước. Alpha-Beta chỉ bỏ những nhánh chắc chắn không ảnh hưởng kết quả.

### 5.3. Ảnh hưởng của hệ số c và số iteration

**Hình 1.** Tỷ lệ không thua của MCTS theo số iteration (trục log), mỗi c một đường. Bàn 3×3 đấu `MinimaxAI` tối ưu, 50 ván mỗi điểm. Thanh lỗi là khoảng tin cậy Wilson 95%. Các điểm được dịch nhẹ theo trục ngang để không đè lên nhau.

![Hình 1](../../figures/hinh1_c_iteration.png)

Nguồn: `data/sweep_c*.csv` – `python -m scripts.exp_c_sweep`, `python -m scripts.exp_c_plot`

**Bảng 3.** Số liệu chi tiết của Hình 1: tỷ lệ không thua (số ván không thua / 50). MCTS không thắng ván nào (W = 0 ở mọi ô), nên số ván không thua chính là số ván hoà.

| Iteration | c = 0.5 | c = 1 | c = 1.4 | c = 2 |
|---|---|---|---|---|
| 100 | 88.0% (44/50) | 86.0% (43/50) | 92.0% (46/50) | 84.0% (42/50) |
| 200 | 90.0% (45/50) | 90.0% (45/50) | 92.0% (46/50) | 92.0% (46/50) |
| 500 | 96.0% (48/50) | 92.0% (46/50) | 100.0% (50/50) | 94.0% (47/50) |
| 1000 | 100.0% (50/50) | 100.0% (50/50) | 98.0% (49/50) | 98.0% (49/50) |
| 2000 | 100.0% (50/50) | 100.0% (50/50) | 100.0% (50/50) | 100.0% (50/50) |
| 5000 | 100.0% (50/50) | 100.0% (50/50) | 100.0% (50/50) | 100.0% (50/50) |

Nguồn: `data/sweep_c*.csv` – `python -m scripts.exp_c_sweep`, `python -m scripts.exp_c_plot`

**Nhận xét.**
- **Ngưỡng đạt 100% không thua:**
  - c = 0,5 và c = 1,0 đạt từ **1 000** iteration.
  - c = 1,4 đạt từ **500** iteration, nhưng ở 1 000 iteration lại thua 1 ván.
  - c = 2,0 đạt từ **2 000** iteration.
  - Từ 2 000 iteration, **mọi c** đều không thua ván nào, và giữ nguyên ở 5 000.
- **Ngân sách nhỏ (100–200 iteration):** cả bốn giá trị c đều thua 4–8 ván (84–92% không thua). c = 1,4 cao nhất hoặc ngang cao nhất (92%), c = 2,0 thấp nhất ở 100 iteration (84%).
- **Chênh lệch giữa các c không có ý nghĩa thống kê:** các khoảng tin cậy chồng lên nhau ở mọi mức iteration. Ví dụ ở 100 iteration, c = 1,4 là [81,2%; 96,8%] còn c = 2,0 là [71,5%; 91,7%]. Với 50 ván, chưa thể khẳng định c nào tốt nhất.
- **So với lý thuyết:** c ≈ √2 ≈ 1,41 là giá trị lý thuyết của UCB1 khi phần thưởng nằm trong [0, 1] [3, 8]. Ở đây nó cho kết quả tốt ở ngân sách nhỏ nhưng không vượt trội rõ rệt. Trên 3×3, số iteration quan trọng hơn nhiều so với c.

### 5.4. Thống kê tại nút gốc và lựa chọn theo N hay W/N

**Bảng 4.** W, N, W/N và UCT của các nước con tại gốc.
- **Thế cờ:** X đã đi ô giữa (1,1), tới lượt O.
- **Cấu hình:** MCTS c = 1,4, 1 000 iteration, seed 7.
- **Góc nhìn:** W tính theo góc nhìn O (thắng 1, hoà 0,5).
- **Ký hiệu:** ★ = N lớn nhất, ◆ = W/N lớn nhất.

Bảng thứ hai dưới đây là ví dụ hai tiêu chí chọn **khác nhau**: cùng thế cờ, nhưng chỉ 60 iteration, seed 25. Seed này được tìm tự động: đó là seed đầu tiên trong 1..40 mà nước có W/N lớn nhất có W/N cao hơn hẳn và N nhỏ hơn hẳn nước có N lớn nhất.

| Nước | W | N | W/N | UCT | Ghi chú |
|---|---|---|---|---|---|
| (2, 0) | 71.0 | 206 | 0.345 | 0.601 | ★ N lớn nhất ◆ W/N lớn nhất |
| (2, 2) | 53.0 | 167 | 0.317 | 0.602 |  |
| (0, 2) | 42.0 | 143 | 0.294 | 0.601 |  |
| (2, 1) | 31.0 | 118 | 0.263 | 0.601 |  |
| (0, 0) | 30.0 | 116 | 0.259 | 0.600 |  |
| (1, 2) | 23.5 | 101 | 0.233 | 0.599 |  |
| (1, 0) | 16.0 | 82 | 0.195 | 0.601 |  |
| (0, 1) | 10.0 | 67 | 0.149 | 0.599 |  |

Nguồn: `data/root_stats_main.csv` – `python -m scripts.exp_root_stats`

**Ví dụ N lớn nhất ≠ W/N lớn nhất** (ngân sách nhỏ, cùng thế cờ):

| Nước | W | N | W/N | UCT | Ghi chú |
|---|---|---|---|---|---|
| (2, 2) | 4.0 | 10 | 0.400 | 1.296 | ★ N lớn nhất |
| (0, 0) | 4.0 | 10 | 0.400 | 1.296 | ★ N lớn nhất |
| (0, 2) | 4.0 | 9 | 0.444 | 1.389 | ◆ W/N lớn nhất |
| (2, 0) | 3.5 | 9 | 0.389 | 1.333 |  |
| (2, 1) | 1.0 | 6 | 0.167 | 1.323 |  |
| (0, 1) | 1.0 | 6 | 0.167 | 1.323 |  |
| (1, 2) | 0.0 | 5 | 0.000 | 1.267 |  |
| (1, 0) | 0.0 | 5 | 0.000 | 1.267 |  |

Nguồn: `data/root_stats_khac.csv` – `python -m scripts.exp_root_stats`

**Nhận xét.**
- **Ở 1 000 iteration, hai tiêu chí trùng nhau:** nước được chọn là góc (2,0), với N = 206/1 000 và W/N = 0,345.
  - **N dồn vào nước tốt:** ba nước nhiều lượt thăm nhất đều là góc. Theo lý thuyết, sau khi X đi giữa, O chỉ hoà được nếu đi góc.
  - **Thống kê chưa phân biệt hết:** góc (0,0) (N = 116) vẫn ít lượt thăm hơn ô cạnh (2,1) (N = 118). 1 000 rollout ngẫu nhiên chưa đủ để tách rõ mọi góc khỏi mọi cạnh.
- **Ở 60 iteration, hai tiêu chí khác nhau:**
  - Chọn theo N được góc (2,2) hoặc (0,0) (N = 10, W/N = 0,400).
  - Chọn theo W/N được góc (0,2) (N = 9, W/N = 0,444).
  - **Chênh lệch W/N chỉ là nhiễu:** bốn góc tương đương nhau do đối xứng. Khoảng 0,389–0,444 sinh ra từ 9–10 lần mô phỏng mỗi nước. Hai nước cạnh (1,2) và (1,0) có W/N = 0,000 chỉ sau 5 lần thăm.

**Bảng 5.** Kết quả 50 ván với `MinimaxAI` khi chọn nước cuối theo N lớn nhất và theo W/N lớn nhất. MCTS c = 1,4, rollout ngẫu nhiên, bàn 3×3, seed 1.

| Iteration | Theo N: W/D/L | Theo N: không thua | Theo W/N: W/D/L | Theo W/N: không thua | Δ không thua (W/N − N, điểm %) |
|---|---|---|---|---|---|
| 50 | 0/42/8 | 84.0% | 0/42/8 | 84.0% | +0.0 |
| 100 | 0/46/4 | 92.0% | 0/45/5 | 90.0% | -2.0 |
| 200 | 0/46/4 | 92.0% | 0/45/5 | 90.0% | -2.0 |

Nguồn: `data/n_vs_wn.csv` – `python -m scripts.exp_n_vs_wn`

**Nhận xét.**
- **Kết quả:** chọn theo N không thua kém chọn theo W/N ở mọi mức. Hai cách bằng nhau ở 50 iteration (84%); ở 100 và 200 iteration, chọn theo N thua 4 ván so với 5 ván.
- **Không có ý nghĩa thống kê:** chênh lệch chỉ là 1 ván trên 50.
- **Kiểm tra chéo:** dòng "theo N" khớp với Bảng 3 (c = 1,4: 46/50 ở cả 100 và 200 iteration), vì cùng seed và cùng cấu hình.

## 6. Thảo luận

### RQ1 – Alpha-Beta giảm bao nhiêu nút?

**Trên cây 3×3 trọn vẹn, Alpha-Beta giảm 99,4% số nút (549 945 → 3 325) mà vẫn chọn cùng nước** (Bảng 1). Trên các thế khác, mức giảm từ 83,9% đến 98,2%. Mức giảm chỉ bằng 0 ở độ sâu 1, nơi không có gì để cắt.

Có hai lý do giải thích mức giảm lớn như vậy:
1. **Cắt tỉa α–β:** khi α ≥ β, các nước còn lại của một nút không thể làm thay đổi giá trị ở gốc nên được bỏ qua.
2. **Sắp xếp nước:** `MinimaxAI` thử nước thắng ngay trước, rồi nước chặn ngay, rồi các ô gần tâm. Khi nước tốt nhất được xét sớm, cửa sổ [α, β] hẹp lại nhanh và phần lớn anh em của nó bị cắt.

Với thứ tự hoàn hảo, lý thuyết cho số nút khoảng O(b^(d/2)) thay vì O(b^d) [2]. Trên 3×3, số nút giảm khoảng 165 lần (549 945 / 3 325). Con số 3 325 nằm giữa mức lý tưởng √549 945 ≈ 742 và mức xấp xỉ 549 945^(3/4) ≈ 20 000 của thứ tự ngẫu nhiên. Nói cách khác, thứ tự xét nước giúp ích rõ rệt nhưng chưa hoàn hảo.

Điều này quyết định khả năng dùng Minimax trên bàn lớn. Trên 15×15, Minimax thuần mất 19 s cho độ sâu 2, còn Alpha-Beta mất 0,9 s. Vì vậy GUI có thể chạy độ sâu 3 trong thời gian chấp nhận được.

### RQ3 – Ảnh hưởng của c và số iteration

**Số iteration là yếu tố quyết định; c chỉ ảnh hưởng ở ngân sách nhỏ, và trong thực nghiệm này ảnh hưởng đó không có ý nghĩa thống kê** (Hình 1, Bảng 3).
- **Ngân sách nhỏ:** ở 100–200 iteration, cả bốn giá trị c đều thua 4–8/50 ván.
- **Ngân sách đủ lớn:** từ 2 000 iteration mọi c đều 100% không thua. c = 0,5 và 1,0 đạt mức này sớm hơn, từ 1 000 iteration.

Về vai trò của c:
- **c nhỏ (0,5):** thiên về khai thác. Trên 3×3, số nước ít, nên khai thác sớm ít rủi ro bỏ sót.
- **c lớn (2,0):** thăm đều các nước kém hơn, nên phí ngân sách khi ngân sách nhỏ. Đây là giá trị kém nhất ở 100 iteration (84%).
- **c ≈ √2:** cao nhất hoặc ngang cao nhất ở 100–500 iteration. Tuy vậy, chênh lệch giữa các c nằm trong khoảng tin cậy, nên không đủ để kết luận.

Giới hạn của kết luận:
- **Chỉ đo được "không thua":** trên 3×3 với đối thủ tối ưu, mọi cấu hình đủ mạnh đều chỉ hoà, nên thực nghiệm không đo được c nào "thắng nhiều hơn".
- **Bàn lớn chưa được đo:** ảnh hưởng của c trên bàn 5 quân, nơi cây rộng hơn và cân bằng khám phá–khai thác quan trọng hơn, chưa được đo do giới hạn thời gian chạy.

### RQ4 – Vì sao chọn nước theo N lớn nhất thay vì W/N lớn nhất?

1. **W/N của nút ít lượt thăm rất nhiễu.** Ở 60 iteration (Bảng 4, seed 25), bốn góc tương đương nhau nhưng W/N dao động 0,389–0,444 chỉ vì mỗi góc có 9–10 mẫu. Chọn theo W/N nghĩa là chọn theo nhiễu. Trường hợp cực đoan: một nước mới thăm 1 lần mà thắng sẽ có W/N = 1,0 và đánh bại mọi nước đã được kiểm chứng hàng trăm lần.
2. **UCT đã dồn lượt thăm vào nước tốt, nên N phản ánh cả giá trị lẫn độ tin cậy.** Nước có W/N cao sẽ được UCT chọn lại nhiều lần. Một nước chỉ giữ được N lớn nếu giá trị của nó vẫn cao sau rất nhiều mẫu. Ở 1 000 iteration (Bảng 4), ★ và ◆ trùng nhau tại góc (2,0), và ba nước có N lớn nhất đều là góc.
3. **N lớn nghĩa là cây con được mở rộng sâu hơn.** Giá trị của nước đó dựa trên nhiều tầng tìm kiếm thật, không chỉ trên vài rollout ngẫu nhiên. Đây cũng là lựa chọn "robust child" mà tài liệu MCTS khuyến nghị [5].
4. **Thực nghiệm (Bảng 5):** chọn theo N thua 8, 4, 4 ván ở 50, 100, 200 iteration; chọn theo W/N thua 8, 5, 5 ván. Chọn theo N không kém hơn ở mức nào.
   - **Giới hạn:** chênh lệch chỉ 1 ván/50, không có ý nghĩa thống kê.
   - **Lý do khác biệt nhỏ:** trên 3×3 mỗi nút gốc có ít con, nên sau 50–200 iteration các nước đã được thăm khá đều.

   Lợi thế của N lớn hơn khi số nước con nhiều và ngân sách nhỏ so với độ rộng cây, như trên bàn 5 quân.
