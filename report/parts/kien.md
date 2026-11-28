<!--
Phần viết của KIÊN cho báo cáo Bài 2. Sơn sẽ ghép file này với son.md thành báo cáo .docx.
- Giữ nguyên tiêu đề mục (## 4., ### 5.1 …) để ghép đúng chỗ.
- Thay mọi [..] bằng số lấy từ CSV/bảng; KHÔNG gõ số tự nghĩ ra.
- Bảng: dán nội dung tables/*.md do script sinh ra (không tự gõ lại).
- Mỗi bảng/hình: có chú thích tự đủ nghĩa + dòng "Nguồn: ...".
Plan chi tiết: xem file plan gửi riêng
-->

## 4. Thiết lập thực nghiệm

**Môi trường.** CPU [..], RAM [..] GB, Windows [..], Python [..]. Code game/AI: bản chụp `TicTacToe_AI@e0a9b48` (thư mục `tictactoe/`), Python thuần, không GPU.

**Đối thủ.** (1) `MinimaxAI` – Minimax + cắt tỉa Alpha-Beta; trên 3×3 tìm trọn cây nên là đối thủ tối ưu. (2) Đối thủ ngẫu nhiên. (3) Bộ giải `perfect` (negamax chính xác, dùng cho số liệu MCTS thuần cũ). (4) MCTS tự đấu.

**Cấu hình MCTS.** UCT với c ∈ {0.5; 1.0; 1.4; 2.0}; iteration ∈ {100, 200, 500, 1000, 2000, 5000}; rollout ngẫu nhiên; chọn nước cuối theo N lớn nhất; trên 3×3 xét mọi ô trống, trên bàn lớn chỉ xét ô cách quân đã đặt ≤ 2; luật ưu tiên thắng/chặn ngay ở gốc: **bật** (có từ commit `52de83a`).

**Độ đo.** Tỷ lệ thắng W/n; tỷ lệ không thua (W + D)/n; khoảng tin cậy Wilson 95%; số nút (Minimax: số lần gọi đệ quy); thời gian mỗi nước.

**Giao thức.** Mỗi cấu hình 50 ván, đổi lượt đi trước 25/25; seed gốc 1 (ván thứ i dùng seed 1 + i); ngân sách theo số iteration (không theo thời gian) để kết quả không phụ thuộc tốc độ máy.

**Giới hạn của thiết lập.** [Trên 3×3 đối thủ tối ưu nên MCTS không thể thắng → dùng tỷ lệ không thua; 50 ván cho CI rộng khoảng ±[..] điểm %; ...]

## 5. Kết quả

### 5.1. Số nút Minimax và Alpha-Beta

**Bảng 1.** Số nút duyệt của Minimax thuần và Minimax + Alpha-Beta trên cùng thế cờ, cùng độ sâu ("full" = tìm trọn cây).

<!-- dán tables/bang1_nodes.md vào đây -->

Nguồn: `data/kien_nodes.csv` – `python -m scripts.kien_k3_nodes`

[Nhận xét: trên cây 3×3 trọn vẹn Alpha-Beta giảm [..]% số nút (549 945 → [..]); tỷ lệ giảm theo độ sâu ở bàn 5×5/15×15 ...; hai thuật toán chọn cùng nước ở mọi dòng; thời gian giảm tương ứng ...]

### 5.3. Ảnh hưởng của hệ số c và số iteration

**Hình 1.** Tỷ lệ không thua của MCTS theo số iteration (trục log), mỗi c một đường; bàn 3×3 đấu `MinimaxAI` tối ưu, 50 ván mỗi điểm, thanh lỗi = khoảng tin cậy Wilson 95%.

![Hình 1](../../figures/hinh1_c_iteration.png)

Nguồn: `data/kien_sweep_c*.csv` – `python -m scripts.kien_k1_sweep`, `python -m scripts.kien_k1_plot`

**Bảng 3.** Số liệu chi tiết của Hình 1 – tỷ lệ không thua (số ván không thua / 50).

<!-- dán tables/bang3_c_iteration.md vào đây -->

[Nhận xét: mỗi c đạt 100% không thua từ [..] iteration; ở ngân sách nhỏ (100–200) c = [..] tốt hơn/kém hơn ...; các CI chồng nhau ở [..] nên chênh lệch không có ý nghĩa thống kê; liên hệ "giá trị lý thuyết √2, thực tế cần tinh chỉnh" ...]

### 5.4. Thống kê tại nút gốc và lựa chọn theo N hay W/N

**Bảng 4.** W, N, W/N và UCT của các nước con tại gốc (thế: X đã đi ô giữa (1,1), O đi; 1000 iteration, seed 7). ★ = N lớn nhất, ◆ = W/N lớn nhất.

<!-- bảng từ data/kien_root_stats_main.csv -->

Nguồn: `data/kien_root_stats_main.csv` – `python -m scripts.kien_k4_root_stats`

[Ví dụ hai tiêu chí khác nhau (data/kien_root_stats_khac.csv, seed [..], [..] iteration): nước [..] có W/N = [..] nhưng N chỉ [..], trong khi nước [..] có N = [..], W/N = [..] ...]

**Bảng 5.** Kết quả 50 ván vs `MinimaxAI` khi chọn nước cuối theo N lớn nhất và theo W/N lớn nhất.

<!-- bảng từ data/kien_n_vs_wn.csv: iteration | theo N: W/D/L, không thua % | theo W/N: W/D/L, không thua % -->

Nguồn: `data/kien_n_vs_wn.csv` – `python -m scripts.kien_k4_n_vs_wn`

## 6. Thảo luận

### RQ1 – Alpha-Beta giảm bao nhiêu nút?

[Alpha-Beta giảm [..]% nút trên cây 3×3 trọn vẹn (549 945 → [..]) mà vẫn chọn cùng nước (Bảng 1). Lý do: cắt tỉa α ≥ β + sắp xếp nước (thắng ngay → chặn ngay → gần tâm) giúp cắt sớm ...]

### RQ3 – Ảnh hưởng của c và số iteration

[Tóm Hình 1/Bảng 3: ngưỡng 0 thua theo từng c; c tác động chủ yếu ở ngân sách nhỏ, khi đủ iteration mọi c hội tụ; giới hạn: 3×3 vs đối thủ tối ưu chỉ đo được "không thua" ...]

### RQ4 – Vì sao chọn nước theo N lớn nhất thay vì W/N lớn nhất?

[(1) W/N của nút có N nhỏ rất nhiễu – ví dụ ở Bảng 4/ví dụ seed [..]. (2) UCT đã dồn lượt thăm vào nước tốt nên N phản ánh cả giá trị lẫn độ tin cậy. (3) N lớn ⇒ cây con được mở rộng sâu, được kiểm chứng nhiều. (4) Thực nghiệm: chọn theo W/N thua [..] ván, theo N thua [..] ván (Bảng 5).]
