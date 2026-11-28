# Bản chụp code game/AI – KHÔNG SỬA

- **Nguồn:** repo nhóm Bài 1 `PhamQuocViet206/TicTacToe_AI`, thư mục `tictactoe/`.
- **Commit:** `e0a9b48` (main, 28/11/2026). Chép bằng `git archive e0a9b48 tictactoe`, bỏ `__pycache__`.
- **Ngày chép:** 28/11/2026.

## Vì sao chép mà không tham chiếu

Bài 2 (báo cáo) có repo riêng. Số liệu trong báo cáo phải gắn với **một phiên bản code cố định**, để ai clone repo này về cũng chạy lại ra đúng số.

## Quy tắc

- **Không sửa file nào trong thư mục này.** Code mới của Bài 2 đặt ở `tools/` và `scripts/`.
- Mọi bảng/hình trong báo cáo ghi "code: TicTacToe_AI@e0a9b48".
- Code ở commit này đã có luật ưu tiên thắng/chặn ngay ở gốc của MCTS (`52de83a`), nên ghi "ưu tiên gốc: bật".
- Khi repo nhóm có bản mới cần dùng, chép lại toàn bộ thư mục và cập nhật commit trong file này. Không vá từng file.

## Kiểm tra bản chụp

```
python -m unittest discover -s tictactoe -p "test_*.py" -t .
```

Trên Windows nên đặt `PYTHONUTF8=1` trước, để tránh lỗi in tiếng Việt ra console cp1252.
