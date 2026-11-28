<!--
Phần viết của SƠN cho báo cáo Bài 2 + nơi ghép cuối cùng.
- Giữ tiêu đề mục để ghép với kien.md theo đúng thứ tự đề: Tóm tắt, 1, 2, 3, 4 (Kiên), 5.1 (Kiên), 5.2, 5.3–5.4 (Kiên), 5.5, 6.
- Số liệu lấy từ data/son_*.csv và results/mcts_item2 (MCTS thuần, commit be5ebf8) – ghi rõ commit + ưu tiên gốc bật/tắt.
-->

# Tóm tắt (≤ 200 từ – viết cuối cùng)

[Bài toán → phương pháp (Minimax + Alpha-Beta, MCTS-UCT, rollout heuristic) → ≥ 3 con số (Bảng 1, Hình 1/Bảng 2, Bảng 6) → kết luận.]

## 1. Giới thiệu

[Bối cảnh "các bài toán thực tế có thể giải quyết bằng AI": ra quyết định đối kháng, tìm kiếm trong không gian trạng thái lớn, cân bằng khai thác/khám phá; ứng dụng ngoài trò chơi (lập lịch, điều phối, AlphaGo → AlphaFold ...).]

[Mục tiêu.]

Câu hỏi nghiên cứu:
- **RQ1.** Alpha-Beta giảm bao nhiêu nút so với Minimax thuần mà vẫn cho cùng kết quả?
- **RQ2.** MCTS-UCT có bao giờ thua trên Tic-Tac-Toe 3×3 không, cần bao nhiêu iteration?
- **RQ3.** Hệ số c và số iteration ảnh hưởng thế nào đến tỷ lệ thắng / không thua?
- **RQ4.** Vì sao chọn nước theo N lớn nhất thay vì W/N lớn nhất?
- **RQ5.** Rollout heuristic cải thiện bao nhiêu so với rollout ngẫu nhiên, và gợi ý gì về value network?

## 2. Phát biểu bài toán

[S₀, Player(s), Actions(s), Result(s, a), Terminal-Test(s), Utility(s, p) cho 3×3/k = 3 và N×N/k = 5; luật freestyle (≥ k quân liên tiếp).]

## 3. Phương pháp

### 3.1. Minimax + Alpha-Beta, hàm lượng giá

[Mã giả; quy ước điểm thắng theo độ sâu; lượng giá cửa sổ k: 4^(n−1), đối phương ×2; sắp nước; ưu tiên thắng/chặn ngay; bán kính 2 trên bàn lớn – theo tictactoe/minimax.py.]

### 3.2. MCTS-UCT

[4 pha; UCT(i) = Wᵢ/Nᵢ + c·√(ln N_p / Nᵢ) + giải thích 2 số hạng; thưởng 1/0.5/0 theo người vừa đi; chọn theo N; ứng viên bán kính 2; ưu tiên thắng/chặn ở gốc.]

### 3.3. Rollout ngẫu nhiên và rollout heuristic

[Random; heuristic: thắng → chặn → điểm Tấn công + Phòng thủ theo (chuỗi, đầu mở) – bảng trọng số từ REPORT_HEURISTIC_ROLLOUT.md của repo nhóm.]

### 3.4. (*) Mô hình hoá Cờ tướng

[Đang thực hiện / không nằm trong bản báo cáo này.]

<!-- Mục 4 do Kiên viết (kien.md) -->

## 5. Kết quả

<!-- 5.1 do Kiên viết -->

### 5.2. Thắng/hoà/thua của MCTS (3×3 và bàn 5 quân)

**Bảng 2.** [chú thích: đối thủ, cấu hình MCTS, số ván, commit, ưu tiên gốc bật/tắt]

[bảng]

Nguồn: `data/son_mcts_3x3_minimax_5000.csv`, `data/son_mcts_board9_minimax.csv`, `data/son_old_*.csv`

[Nhận xét.]

<!-- 5.3, 5.4 do Kiên viết -->

### 5.5. So sánh rollout ngẫu nhiên và heuristic

**Bảng 6.** [chú thích]

[bảng]

Nguồn: `data/son_rollout.csv` (hoặc REPORT_HEURISTIC_ROLLOUT.md, n = 20 < 50)

[Nhận xét.]

## 6. Thảo luận

<!-- RQ1, RQ3, RQ4 do Kiên viết -->

### RQ2 – MCTS có bao giờ thua trên 3×3?

[“0 thua trong n ván với ≥ X iteration” + kiểm toàn diện; phân biệt kiểm chứng thực nghiệm và chứng minh; nhắc Hình 1.]

### RQ5 – Rollout heuristic và value network

[random → heuristic → V(s) học được; AlphaGo trộn rollout và value (λ), AlphaZero bỏ rollout; mức cải thiện đo được.]

### Hạn chế

[≥ 3: Python chậm trên 15×15; CI rộng với 50 ván; lượng giá thủ công; luật cứng ở gốc; bàn 9×9 thay 15×15 ...]

## Tài liệu tham khảo

1. [Russell & Norvig – Artificial Intelligence: A Modern Approach]
2. [Kocsis & Szepesvári (2006) – Bandit based Monte-Carlo Planning]
3. [Coulom (2006) – Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search]
4. [Silver et al. (2016, 2017) – AlphaGo, AlphaZero]
5. [Knuth & Moore (1975) – An Analysis of Alpha-Beta Pruning]
