| Iteration | Random W/D/L | Random không thua | Random s/nước | Heuristic W/D/L | Heuristic không thua | Heuristic s/nước | Δ không thua (điểm %) |
|---|---|---|---|---|---|---|---|
| 50 | 0/42/8 | 84.0% | 0.0175 | 0/50/0 | 100.0% | 0.0425 | +16.0 |
| 100 | 0/46/4 | 92.0% | 0.0463 | 0/50/0 | 100.0% | 0.0885 | +8.0 |
| 200 | 0/46/4 | 92.0% | 0.0791 | 0/50/0 | 100.0% | 0.1318 | +8.0 |
| 500 | 0/50/0 | 100.0% | 0.1807 | 0/50/0 | 100.0% | 0.2601 | +0.0 |

Nguồn: data/rollout_random.csv, data/rollout_heuristic.csv – python -m scripts.exp_rollout

**Bảng 6b.** Đối kháng trực tiếp heuristic vs random trên bàn lớn (số liệu báo cáo rollout của nhóm).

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

Nguồn: data/rollout_toan_n20.csv (n < 50 – chỉ để tham khảo)
