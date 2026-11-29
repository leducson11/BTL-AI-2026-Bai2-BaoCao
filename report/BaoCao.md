# Tóm tắt

Báo cáo xem trò chơi k quân thẳng hàng (Tic-Tac-Toe 3×3 và bàn 5 quân) như một bài toán ra quyết định đối kháng mà AI có thể giải. Nhóm cài đặt Minimax với cắt tỉa Alpha-Beta và hàm lượng giá theo cửa sổ, cùng MCTS-UCT với rollout ngẫu nhiên và rollout heuristic. Mỗi cấu hình được đánh giá qua 50 ván có đổi lượt đi trước. Trên cây 3×3 trọn vẹn (549 945 nút), Alpha-Beta giảm 99,4% số nút mà vẫn chọn cùng nước. Từ 2 000 iteration, MCTS không thua ván nào trước đối thủ tối ưu với mọi c từ 0,5 đến 2,0, và không thua trên toàn bộ 561 nhánh phản ứng của đối thủ. Rollout heuristic đạt 100% không thua chỉ với 50 iteration, trong khi rollout ngẫu nhiên cần 500. Trên bàn 9×9, MCTS 200 iteration thua cả 50 ván trước Minimax độ sâu 3. Kết luận: MCTS-UCT đủ mạnh để không thua ở Tic-Tac-Toe, còn trên bàn lớn chất lượng ước lượng ở lá quyết định sức mạnh. Đó là bài học dẫn tới value network.

## 1. Giới thiệu

Nhiều bài toán thực tế có chung một cấu trúc: tác tử phải chọn hành động tốt trong một không gian trạng thái rất lớn, có đối thủ hoặc môi trường bất định, và chỉ có ngân sách tính toán hữu hạn. Lập lịch và điều phối tài nguyên, lập kế hoạch cho robot, hay thiết kế lộ trình tổng hợp hoá học đều là những ví dụ. Hai họ kỹ thuật kinh điển của Trí tuệ nhân tạo cho dạng bài toán này là **tìm kiếm đối kháng** (Minimax với cắt tỉa Alpha-Beta) và **tìm kiếm cây Monte Carlo** (MCTS). MCTS cân bằng giữa *khai thác* các lựa chọn đang tỏ ra tốt và *khám phá* các lựa chọn ít được thử. MCTS là lõi của AlphaGo [6, 7], và cũng đã được dùng để lập kế hoạch tổng hợp phân tử trong hoá học [9]. Điều này cho thấy các kỹ thuật học trên trò chơi có thể chuyển sang bài toán ngoài trò chơi.

Báo cáo dùng trò chơi **k quân thẳng hàng** (Tic-Tac-Toe 3×3 với k = 3 và bàn N×N với k = 5) làm môi trường thử nghiệm có kiểm soát. Trên bàn 3×3 biết chắc lời giải tối ưu là hoà, nên có thể kiểm chứng chính xác các thuật toán. Bàn 5 quân đủ lớn để thấy rõ giới hạn của tìm kiếm vét cạn. Mục tiêu của báo cáo:
1. cài đặt và so sánh Minimax và Alpha-Beta;
2. cài đặt MCTS-UCT và kiểm chứng rằng trên Tic-Tac-Toe thuật toán không bao giờ thua;
3. khảo sát ảnh hưởng của hệ số c và số iteration;
4. giải thích lựa chọn nước đi theo số lượt thăm N;
5. đo mức cải thiện khi thay rollout ngẫu nhiên bằng rollout heuristic.

Câu hỏi nghiên cứu:
- **RQ1.** Alpha-Beta giảm bao nhiêu nút so với Minimax thuần mà vẫn cho cùng kết quả?
- **RQ2.** MCTS-UCT có bao giờ thua trên Tic-Tac-Toe 3×3 không, cần bao nhiêu iteration?
- **RQ3.** Hệ số c và số iteration ảnh hưởng thế nào đến tỷ lệ thắng / không thua?
- **RQ4.** Vì sao chọn nước theo N lớn nhất thay vì W/N lớn nhất?
- **RQ5.** Rollout heuristic cải thiện bao nhiêu so với rollout ngẫu nhiên, và gợi ý gì về value network?

## 2. Phát biểu bài toán

Trò chơi k quân thẳng hàng trên bàn N×N là trò chơi đối kháng hai người, tổng bằng không, thông tin đầy đủ và tất định. Ta định nghĩa hình thức như sau:

- **Trạng thái đầu S₀:** bàn N×N rỗng; X đi trước (mã hoá X = 1, O = −1, ô trống = 0).
- **Player(s):** người đến lượt. X nếu số quân đã đặt là chẵn, O nếu lẻ.
- **Actions(s):** tập ô trống, mỗi ô là một cặp (hàng, cột). Tập này rỗng khi ván đã kết thúc.
- **Result(s, a):** trạng thái mới sau khi Player(s) đặt quân vào ô a.
- **Terminal-Test(s):** đúng khi một bên có **ít nhất k** quân liên tiếp theo hàng, cột hoặc một trong hai đường chéo (luật *freestyle*: chuỗi dài hơn k vẫn tính thắng), hoặc khi bàn đầy.
- **Utility(s, p):** +1 nếu p thắng, −1 nếu p thua, 0 nếu hoà. MCTS dùng thang tương đương 1 / 0,5 / 0.

Hai cấu hình được dùng:
- **3×3, k = 3:** Tic-Tac-Toe cổ điển, có 5 478 trạng thái hợp lệ. Cây trò chơi đầy đủ mà Minimax thuần duyệt gồm 549 945 nút (Bảng 1). Giá trị lý thuyết là hoà.
- **N×N, k = 5** (N = 9, 10 hoặc 15): bàn 5 quân. Số trạng thái có thể lên tới cỡ 3^225 ≈ 10^107 khi N = 15, nên không thể tìm kiếm vét cạn. Phải dùng giới hạn độ sâu, hàm lượng giá hoặc lấy mẫu.

## 3. Phương pháp

### 3.1. Minimax + Alpha-Beta, hàm lượng giá

Minimax [1] gán cho mỗi trạng thái giá trị theo góc nhìn của AI: tại nút của AI lấy giá trị lớn nhất của các con, tại nút đối phương lấy giá trị nhỏ nhất. Alpha-Beta giữ hai cận α (giá trị tốt nhất MAX đã chắc chắn) và β (tốt nhất MIN đã chắc chắn) và bỏ qua nhánh con khi α ≥ β, nên cho **cùng giá trị gốc** với Minimax nhưng duyệt ít nút hơn [2].

```
function AB(s, d, α, β, max):
    if Terminal-Test(s): return ±(10^6 + d) hoặc 0       # thắng sớm có điểm cao hơn
    if d = 0: return Eval(s)
    for a in Order(Candidates(s)):
        v = AB(Result(s, a), d − 1, α, β, not max)
        if max: α = max(α, v) else: β = min(β, v)
        if α ≥ β: break                                     # cắt tỉa
    return α nếu max, ngược lại β
```

Các chi tiết cài đặt:
- **Điểm thắng/thua:** ±(10⁶ + số tầng còn lại). AI vì vậy ưu tiên thắng nhanh và thua chậm.
- **Hàm lượng giá Eval(s):** xét mọi cửa sổ k ô liên tiếp theo 4 hướng. Cửa sổ chỉ có quân AI, gồm n quân, được 4^(n−1) điểm. Cửa sổ chỉ có quân đối phương bị trừ 2 × 4^(n−1) (thiên phòng thủ). Cửa sổ có quân của cả hai bên được 0. Cộng thêm một điểm vị trí nhỏ: mỗi quân được N − (khoảng cách Chebyshev tới tâm), để ưu tiên vùng giữa bàn.
- **Sắp xếp nước:** thắng ngay trước, rồi chặn nước thắng ngay của đối phương, rồi tới các ô gần tâm. Sắp nước tốt làm cắt tỉa xảy ra sớm. Tại gốc, nếu có nước thắng ngay hoặc phải chặn ngay thì trả về luôn.
- **Ứng viên:** bàn ≤ 5×5 xét mọi ô trống. Bàn lớn hơn chỉ xét ô trống cách quân đã đặt ≤ 2 ô.
- **Độ sâu tự động:** tìm trọn tới cuối ván khi còn ≤ 10 ô trống (Alpha-Beta), ngược lại tìm tới độ sâu 3 rồi dùng hàm lượng giá. Trên 3×3 vì vậy Minimax tìm trọn và là đối thủ tối ưu.

### 3.2. MCTS-UCT

MCTS [4, 5] xây dần một cây tìm kiếm bằng các lần lặp (iteration). Mỗi lần lặp gồm bốn pha, chạy trên một bản sao của trạng thái:
1. **Selection:** từ gốc đi xuống, tại mỗi nút chọn con có UCT lớn nhất, cho tới khi gặp nút còn nước chưa thử hoặc nút kết thúc.
2. **Expansion:** thêm một nước chưa thử, chọn ngẫu nhiên có seed.
3. **Simulation (rollout):** chơi tiếp tới hết ván theo một chính sách rollout (mục 3.3).
4. **Backpropagation:** cộng kết quả vào N (số lượt thăm) và W (tổng thưởng) của mọi nút trên đường đi.

Công thức chọn con [3, 8]:

  UCT(i) = Wᵢ/Nᵢ + c·√(ln N_p / Nᵢ)

- **Số hạng 1 (khai thác)** Wᵢ/Nᵢ là tỷ lệ thắng ước lượng của nước i.
- **Số hạng 2 (khám phá)** tăng khi nút cha được thăm nhiều (N_p tăng) mà nút con i ít được thử (Nᵢ đứng yên). Nhờ đó các nước bị bỏ quên dần được thử lại.
- **Nút chưa thăm** (Nᵢ = 0) có UCT = +∞ nên luôn được thử trước.
- **Hằng số c** cân bằng hai số hạng. Giá trị lý thuyết là √2 ≈ 1,4, nhưng thực tế cần tinh chỉnh (mục 5.3).

Các chi tiết cài đặt:
- **Thưởng:** thắng 1, hoà 0,5, thua 0, tính theo góc nhìn **người vừa đi nước dẫn vào nút**. Khi lan truyền lên mỗi tầng, thưởng đổi thành 1 − r. Nhờ vậy nút cha chọn con theo W/N chính là chọn nước tốt cho người đang đi ở nút cha.
- **Chọn nước cuối:** theo **N lớn nhất** (robust child) chứ không theo W/N lớn nhất; giải thích ở RQ4.
- **Ứng viên:** trên bàn lớn chỉ mở rộng ô trống cách quân đã đặt ≤ 2 ô; bàn rỗng đi ô giữa. Rollout vẫn chơi trên toàn bàn.
- **Ưu tiên ở gốc:** nếu bên đi có nước thắng ngay thì chỉ xét các nước đó; nếu không mà đối phương có nước thắng ngay thì chỉ xét nước chặn. Số liệu ghi rõ có hay không có luật này.

### 3.3. Rollout ngẫu nhiên và rollout heuristic

- **Rollout ngẫu nhiên:** mỗi bước chọn đều một ô trống.
- **Rollout heuristic:** mỗi bước làm theo thứ tự sau:
  1. Có nước thắng ngay thì đi nước đó.
  2. Không có thì chặn nước thắng ngay của đối phương.
  3. Không có cả hai thì chấm điểm mỗi ô ứng viên (ô trống cách quân đã đặt ≤ 1 ô) bằng tổng **Tấn công + Phòng thủ** trên 4 hướng, theo độ dài chuỗi và số đầu mở mà nước đó tạo ra (cho mình) hoặc chặn (của đối phương). Chọn ngẫu nhiên trong các ô có điểm cao nhất.

| Mẫu chuỗi (độ dài, số đầu mở) | (4, 2) | (4, 1) | (3, 2) | (3, 1) | (2, 2) | (2, 1) |
|---|---|---|---|---|---|---|
| Điểm Tấn công | 10 000 | 2 000 | 800 | 200 | 60 | 15 |
| Điểm Phòng thủ | 8 000 | 1 500 | 600 | 120 | 30 | 10 |

Rollout heuristic dùng tri thức cục bộ về thế cờ để mô phỏng giống một người chơi hợp lý hơn. Đổi lại, mỗi bước tốn nhiều phép tính hơn rollout ngẫu nhiên.

### 3.4. (*) Mô hình hoá Cờ tướng

Phần mở rộng Cờ tướng đang được thực hiện và không nằm trong phạm vi bản báo cáo này.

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

### 5.2. Thắng/hoà/thua của MCTS (3×3 và bàn 5 quân)

**Bảng 2.** Thắng/hoà/thua của MCTS (c = 1,4, rollout ngẫu nhiên, chọn nước theo N). Mỗi dòng 50 ván, đổi lượt đi trước 25/25, seed 1, thống kê theo góc nhìn MCTS. "Không thua" kèm khoảng tin cậy Wilson 95%. Bảng có hai phiên bản code:
- **MCTS thuần:** commit `be5ebf8`, chưa có luật ưu tiên ở gốc.
- **MCTS có ưu tiên thắng/chặn ở gốc:** commit `e0a9b48`.

"Bộ giải tối ưu" là negamax giải trọn 3×3, chọn ngẫu nhiên giữa các nước tối ưu. "Minimax" là `MinimaxAI` của nhóm: tối ưu trên 3×3, chỉ tìm tới độ sâu 3 trên 9×9.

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

Nguồn: `data/mcts_3x3_minimax_5000.csv` và `data/mcts_board9_minimax.csv` (`python -m scripts.exp_mcts_wdl`); `data/old_*.csv` (MCTS thuần, xem README). Kiểm tra toàn diện: `data/old_exhaustive.txt`.

**Nhận xét – bàn 3×3:**
- **Ngân sách nhỏ vẫn có thể thua:** MCTS thuần thua 14, 9 và 8 ván trước đối thủ tối ưu ở 100, 200 và 500 iteration. Ở 1 000 iteration còn thua 1 ván.
- **Đủ ngân sách thì không thua:** từ **2 000 iteration** MCTS không thua ván nào. Với 5 000 iteration, MCTS hoà toàn bộ 50 ván trước đối thủ tối ưu, thắng 48/50 ván trước người chơi ngẫu nhiên (2 hoà) và hoà toàn bộ 50 ván khi tự đấu.
- **Kiểm tra toàn diện:** ngoài các ván ngẫu nhiên, nhóm cho MCTS (5 000 iteration, seed 1) đối mặt với **mọi** chuỗi phản ứng có thể của đối thủ, gồm 100 nhánh khi MCTS đi trước và 461 nhánh khi đi sau. MCTS không thua nhánh nào: thắng 478, hoà 83.
- **Có luật ưu tiên ở gốc:** MCTS 5 000 iteration hoà toàn bộ 50 ván với `MinimaxAI` tối ưu.

**Nhận xét – bàn 5 quân:**
- **15×15:** với 100 iteration, MCTS thắng người chơi ngẫu nhiên 41/50 ván nhưng vẫn thua 9 ván.
- **9×9:** với 200 iteration, MCTS **thua cả 50 ván** trước Minimax độ sâu 3. Trên bàn lớn, vài trăm lần mô phỏng ngẫu nhiên không đủ để ước lượng đúng giá trị các nước. Minimax thì nhìn trước 3 nửa nước và dùng hàm lượng giá theo mẫu, nên luôn tạo hoặc chặn được chuỗi nguy hiểm trước. Kết quả này cho thấy giới hạn của MCTS khi ngân sách nhỏ và rollout không có tri thức. Đây cũng là lý do rollout heuristic (mục 5.5) và value network trở nên cần thiết.

Lưu ý: thời gian mỗi nước được đo khi nhiều thực nghiệm chạy song song trên cùng máy, nên chỉ dùng để so sánh tương đối.

### 5.3. Ảnh hưởng của hệ số c và số iteration

**Hình 1.** Tỷ lệ không thua của MCTS theo số iteration (trục log), mỗi c một đường. Bàn 3×3 đấu `MinimaxAI` tối ưu, 50 ván mỗi điểm. Thanh lỗi là khoảng tin cậy Wilson 95%. Các điểm được dịch nhẹ theo trục ngang để không đè lên nhau.

![Hình 1](figures/hinh1_c_iteration.png)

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

### 5.5. So sánh rollout ngẫu nhiên và heuristic

**Bảng 6.** MCTS (c = 1,4, ưu tiên gốc: bật) dùng rollout ngẫu nhiên và rollout heuristic, cùng đấu đối thủ cố định `MinimaxAI` (tối ưu) trên bàn 3×3. Mỗi mức iteration 50 ván, đổi lượt đi trước 25/25, seed 1. "s/nước" là thời gian trung bình mỗi nước của MCTS.

| Iteration | Random W/D/L | Random không thua | Random s/nước | Heuristic W/D/L | Heuristic không thua | Heuristic s/nước | Δ không thua (điểm %) |
|---|---|---|---|---|---|---|---|
| 50 | 0/42/8 | 84.0% | 0.0175 | 0/50/0 | 100.0% | 0.0425 | +16.0 |
| 100 | 0/46/4 | 92.0% | 0.0463 | 0/50/0 | 100.0% | 0.0885 | +8.0 |
| 200 | 0/46/4 | 92.0% | 0.0791 | 0/50/0 | 100.0% | 0.1318 | +8.0 |
| 500 | 0/50/0 | 100.0% | 0.1807 | 0/50/0 | 100.0% | 0.2601 | +0.0 |

Nguồn: `data/rollout_random.csv`, `data/rollout_heuristic.csv` – `python -m scripts.exp_rollout`

Nhận xét:
- **Cùng số iteration:** rollout heuristic không thua ván nào ngay từ 50 iteration. Rollout ngẫu nhiên thua 8 ván ở 50 iteration, 4 ván ở 100 và 200 iteration, và chỉ đạt 100% không thua ở 500 iteration. Heuristic đạt cùng mức "không thua" với số iteration ít hơn khoảng 10 lần. Tỷ lệ thắng của cả hai đều bằng 0 vì đối thủ chơi tối ưu.
- **Chi phí:** mỗi nước của MCTS dùng rollout heuristic chậm hơn khoảng 1,4–2,4 lần, vì mỗi bước mô phỏng phải chấm điểm các ô ứng viên.
- **Cùng ngân sách thời gian:** heuristic vẫn có lợi. Heuristic 50 iteration (0,043 s/nước) không thua 100%, còn random 100 iteration (0,046 s/nước) chỉ đạt 92%. Tương tự, heuristic 100 iteration (0,088 s) đạt 100%, còn random 200 iteration (0,079 s) đạt 92%.

**Bảng 6b.** Tham khảo trên bàn lớn: MCTS-heuristic đấu trực tiếp MCTS-random (số liệu báo cáo rollout của nhóm, mỗi cấu hình 10–20 ván, **n < 50**).

| Chế độ | Bàn | n | Iteration H / R | Ngân sách TG/nước | Heuristic W/D/L | Heuristic thắng | H s/nước | R s/nước |
|---|---|---|---|---|---|---|---|---|
| cùng iteration | 10×10, k=5 | 20 | 30 / 30 | — | 19/0/1 | 95.0% | 0.1069 | 0.0100 |
| cùng iteration | 10×10, k=5 | 20 | 50 / 50 | — | 20/0/0 | 100.0% | 0.1766 | 0.0168 |
| cùng iteration | 10×10, k=5 | 20 | 100 / 100 | — | 19/0/1 | 95.0% | 0.3257 | 0.0341 |
| cùng iteration | 15×15, k=5 | 10 | 30 / 30 | — | 8/0/2 | 80.0% | 0.1403 | 0.0302 |
| cùng iteration | 15×15, k=5 | 10 | 50 / 50 | — | 10/0/0 | 100.0% | 0.2696 | 0.0530 |
| cùng thời gian | 10×10, k=5 | 20 | 79.7 / 160.5 | 0.05 s | 17/0/3 | 85.0% | 0.0526 | 0.0502 |
| cùng thời gian | 10×10, k=5 | 20 | 177.3 / 303.7 | 0.10 s | 16/0/4 | 80.0% | 0.1033 | 0.1003 |
| cùng thời gian | 15×15, k=5 | 10 | 96.8 / 116.8 | 0.10 s | 10/0/0 | 100.0% | 0.1062 | 0.1006 |

Nguồn: `data/rollout_toan_n20.csv`

Trên bàn 10×10 và 15×15, rollout heuristic thắng 80–100% các ván đối kháng trực tiếp ở cùng số iteration, dù chậm hơn khoảng 5–10 lần mỗi nước. Khi cho hai bên cùng thời gian mỗi nước, heuristic chỉ chạy được khoảng 50–80% số iteration của random nhưng vẫn thắng 80–100%. Vì số ván ít, các con số này chỉ cho thấy xu hướng, chưa đủ để kết luận thống kê.

## 6. Thảo luận

### RQ1 – Alpha-Beta giảm bao nhiêu nút?

**Trên cây 3×3 trọn vẹn, Alpha-Beta giảm 99,4% số nút (549 945 → 3 325) mà vẫn chọn cùng nước** (Bảng 1). Trên các thế khác, mức giảm từ 83,9% đến 98,2%. Mức giảm chỉ bằng 0 ở độ sâu 1, nơi không có gì để cắt.

Có hai lý do giải thích mức giảm lớn như vậy:
1. **Cắt tỉa α–β:** khi α ≥ β, các nước còn lại của một nút không thể làm thay đổi giá trị ở gốc nên được bỏ qua.
2. **Sắp xếp nước:** `MinimaxAI` thử nước thắng ngay trước, rồi nước chặn ngay, rồi các ô gần tâm. Khi nước tốt nhất được xét sớm, cửa sổ [α, β] hẹp lại nhanh và phần lớn anh em của nó bị cắt.

Với thứ tự hoàn hảo, lý thuyết cho số nút khoảng O(b^(d/2)) thay vì O(b^d) [2]. Trên 3×3, số nút giảm khoảng 165 lần (549 945 / 3 325). Con số 3 325 nằm giữa mức lý tưởng √549 945 ≈ 742 và mức xấp xỉ 549 945^(3/4) ≈ 20 000 của thứ tự ngẫu nhiên. Nói cách khác, thứ tự xét nước giúp ích rõ rệt nhưng chưa hoàn hảo.

Điều này quyết định khả năng dùng Minimax trên bàn lớn. Trên 15×15, Minimax thuần mất 19 s cho độ sâu 2, còn Alpha-Beta mất 0,9 s. Vì vậy GUI có thể chạy độ sâu 3 trong thời gian chấp nhận được.

### RQ2 – MCTS có bao giờ thua trên 3×3?

**Không, nếu đủ số iteration; có thể thua nếu ngân sách nhỏ.** Bảng 2 cho thấy:
- **MCTS thuần:** thua 14/50 ván ở 100 iteration, số ván thua giảm dần, và không thua ván nào từ 2 000 iteration.
- **Kiểm tra toàn diện:** ở 5 000 iteration, MCTS không thua trên toàn bộ 561 nhánh phản ứng của đối thủ.
- **Có luật ưu tiên ở gốc:** MCTS 5 000 iteration hoà cả 50 ván với `MinimaxAI` tối ưu.
- **Ảnh hưởng của c:** Hình 1 và Bảng 3 lặp lại thực nghiệm với c ∈ {0,5; 1,0; 1,4; 2,0}. c = 0,5 và c = 1,0 đạt 100% không thua từ 1 000 iteration, c = 2,0 từ 2 000. c = 1,4 đạt từ 500, nhưng ở 1 000 còn thua 1 ván. Từ 2 000 iteration, mọi giá trị c đều không thua ván nào.

Kết quả này phù hợp với lý thuyết. UCT bảo đảm mọi nước đều được thử lại vô hạn lần khi số iteration tăng. Xác suất chọn sai nước tối ưu tại gốc tiến về 0 khi số iteration → ∞, tức MCTS-UCT hội tụ về lời giải minimax [3]. Với ngân sách hữu hạn, các ván thua đến từ những đòn chiến thuật hiếm mà cây chưa kịp khám phá đủ sâu, điển hình là đối thủ tạo hai đường thắng cùng lúc. Luật ưu tiên thắng/chặn ở gốc vá bớt lỗi này, nên giúp MCTS không thua với ít iteration hơn.

Cần phân biệt rõ hai điều:
- **Điều nhóm kiểm chứng:** "0 thua trong 50 ván ở mỗi mức ≥ 2 000 iteration" và "0 thua trên mọi phản ứng của đối thủ với một seed" là kết quả **thực nghiệm**, không phải chứng minh cho mọi seed.
- **Phạm vi áp dụng:** tính chất "không bao giờ thua" chỉ đúng ở Tic-Tac-Toe 3×3, nơi cây đủ nhỏ để MCTS phủ được. Trên bàn 5 quân, MCTS ít iteration vẫn thua (Bảng 2: 9×9 thua 50/50 trước Minimax độ sâu 3).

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

### RQ5 – Rollout heuristic và value network

Rollout heuristic cải thiện rõ **hiệu quả mẫu** của MCTS (Bảng 6):
- **Ở 50 iteration:** tỷ lệ không thua tăng từ 84% lên 100% (+16 điểm %). Heuristic đạt "không thua" ở 50 iteration, trong khi rollout ngẫu nhiên cần 500 iteration.
- **Ở cùng ngân sách thời gian:** heuristic vẫn tốt hơn, dù mỗi nước chậm hơn 1,4–2,4 lần.
- **Trên bàn lớn:** MCTS-heuristic thắng phần lớn các ván đấu MCTS-random (Bảng 6b, n < 50).

Bài học là **chất lượng của phép ước lượng giá trị ở lá quan trọng hơn số lượng mô phỏng**. Về bản chất, một lần rollout là phép ước lượng giá trị V(s) của trạng thái lá bằng cách chơi thử tới cuối ván:
- **Rollout ngẫu nhiên** cho ước lượng không thiên lệch về luật chơi nhưng phương sai lớn. Nó thường bỏ lỡ nước thắng/chặn hiển nhiên, nên cần rất nhiều lần lặp mới hội tụ.
- **Rollout heuristic** đưa tri thức con người (thắng ngay, chặn ngay, giá trị của chuỗi mở) vào phép ước lượng này. Nhờ đó V(s) chính xác hơn với ít mô phỏng hơn.

Đây chính là tiền thân của **value network**:
- **AlphaGo [6]** thay một phần rollout bằng một mạng nơ-ron học V(s) từ dữ liệu ván cờ. Giá trị lá được trộn giữa value network và kết quả rollout theo hệ số λ = 0,5.
- **AlphaGo Zero [7]** bỏ hẳn rollout, đánh giá lá hoàn toàn bằng mạng học từ tự chơi.

Chuỗi phát triển vì vậy là: rollout ngẫu nhiên (không tri thức) → rollout heuristic (tri thức thủ công) → value network (tri thức học được). Mỗi bước giảm phương sai của ước lượng ở lá và giảm số mô phỏng cần thiết, đổi lại chi phí tính toán cho mỗi lần đánh giá tăng lên. Thực nghiệm nhỏ của nhóm cho thấy đúng đánh đổi đó.

### Hạn chế

- **Tốc độ:** cài đặt bằng Python thuần nên chậm trên bàn lớn. MCTS 1 000 iteration trên 15×15 mất khoảng 12–17 s mỗi nước, rollout heuristic còn chậm hơn nhiều. Vì vậy thực nghiệm bàn 5 quân dùng bàn nhỏ hơn hoặc ít iteration hơn.
- **Số ván:** mỗi cấu hình chỉ 50 ván, khoảng tin cậy 95% rộng (tới khoảng ±13 điểm %). Các chênh lệch nhỏ giữa các giá trị c hoặc giữa hai chính sách rollout có thể không có ý nghĩa thống kê.
- **Kiểm chứng "không bao giờ thua"** là thực nghiệm trên số ván hữu hạn (kèm duyệt mọi phản ứng của đối thủ ở một seed), không phải chứng minh.
- **Tri thức thủ công:** hàm lượng giá của Minimax và trọng số của rollout heuristic do con người đặt, chưa được tinh chỉnh bằng dữ liệu.
- **Luật ưu tiên thắng/chặn ở gốc** giúp MCTS mạnh hơn khi ít iteration, nhưng là tri thức cứng. Số liệu "không thua" khi có luật này không còn hoàn toàn là của MCTS thuần, nên báo cáo trình bày cả hai.
- **Đối thủ Minimax tất định:** khi hoà điểm, nó luôn chọn cùng nước, nên các ván có thể lặp lại. Độ đa dạng của ván chủ yếu đến từ MCTS.

## Tài liệu tham khảo

1. S. Russell, P. Norvig. *Artificial Intelligence: A Modern Approach*, 4th ed. Pearson, 2020.
2. D. E. Knuth, R. W. Moore. An analysis of alpha-beta pruning. *Artificial Intelligence*, 6(4):293–326, 1975.
3. L. Kocsis, C. Szepesvári. Bandit based Monte-Carlo planning. *ECML 2006*, LNCS 4212, pp. 282–293, 2006.
4. R. Coulom. Efficient selectivity and backup operators in Monte-Carlo tree search. *Computers and Games 2006*, LNCS 4630, pp. 72–83, 2007.
5. C. B. Browne et al. A survey of Monte Carlo tree search methods. *IEEE Transactions on Computational Intelligence and AI in Games*, 4(1):1–43, 2012.
6. D. Silver et al. Mastering the game of Go with deep neural networks and tree search. *Nature*, 529:484–489, 2016.
7. D. Silver et al. Mastering the game of Go without human knowledge. *Nature*, 550:354–359, 2017.
8. P. Auer, N. Cesa-Bianchi, P. Fischer. Finite-time analysis of the multiarmed bandit problem. *Machine Learning*, 47:235–256, 2002.
9. M. H. S. Segler, M. Preuss, M. P. Waller. Planning chemical syntheses with deep neural networks and symbolic AI. *Nature*, 555:604–610, 2018.
