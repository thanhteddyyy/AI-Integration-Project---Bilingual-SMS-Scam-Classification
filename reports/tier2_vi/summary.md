# Tầng 2 tiếng Việt – kết quả train và đánh giá

Sinh tự động bởi `scripts/train_tier2.py`. Số liệu là %, trừ cột số tin.

## 1. Dữ liệu (số tin / số khuôn)

|                      |   train_rows |   train_families |   validation_rows |   validation_families |   test_rows |   test_families |
|:---------------------|-------------:|-----------------:|------------------:|----------------------:|------------:|----------------:|
| banking_finance      |           98 |               40 |                19 |                    17 |          19 |              17 |
| gov_utility_services |           74 |               44 |                14 |                    14 |          14 |              14 |
| delivery_logistics   |           23 |               16 |                 4 |                     4 |           4 |               4 |
| job_task_scam        |           39 |               23 |                 8 |                     8 |           8 |               8 |
| investment           |           34 |               20 |                 8 |                     8 |           7 |               7 |
| loan_debt            |           19 |               16 |                 4 |                     4 |           4 |               4 |
| prize_lottery        |           72 |               55 |                15 |                    15 |          15 |              15 |
| social_impersonation |           17 |                8 |                 3 |                     1 |           3 |               1 |
| other_scam           |           62 |               60 |                11 |                    11 |          10 |              10 |
| TOTAL                |          438 |              282 |                86 |                    82 |          84 |              80 |

Train gồm cả **43 tin scam crawl thật** (đợt 1–2, mọi kênh – chỉ lấy tin lừa đảo chính). Validation/test chỉ có tin của Tuấn, giữ nguyên. Tin crawl không đưa vào: {'family_in_tier2_val_or_test': 1} (chi tiết `data/processed_tier2_vi/crawl_train_skipped.csv`).

Tập external (đợt crawl mới, không dùng để train): 9 tin scam – new template: 7, known template: 2

## 2. So sánh model

**Quy tắc chọn (chốt 27/11): CV macro-F1 trung bình cao nhất** – 5 lượt, chia theo khuôn trên train+val; chênh nhau ít hơn 1 độ lệch thì coi như ngang, chọn model đơn giản hơn. Val 1 lần chỉ để tham khảo (~85 tin, dao động mạnh). Test, crawl và chuỗi chỉ để báo cáo, không dùng để chọn.

| Model | Val macro-F1 | Val acc | CV macro-F1 (±std) | Test macro-F1 | Test acc | Test macro-F1 mức nhóm | Crawl acc | Chuỗi T1→T2 |
|---|---|---|---|---|---|---|---|---|
| naive_bayes | 73.0 | 73.3 | 70.2 ± 4.5 | 72.5 | 83.3 | 70.8 | 66.7 | 55.6 |
| svm | 80.0 | 81.4 | 79.5 ± 4.6 | 76.1 | 85.7 | 71.6 | 66.7 | 55.6 |
| charcnn | 77.8 | 74.4 | 61.9 ± 8.1 | 58.2 | 70.2 | 56.0 | 55.6 | 44.4 |

**Model được chọn theo CV macro-F1: `svm`**

## 3. F1 từng lớp trên test (recall: k/n, khoảng tin cậy 95%)

| Lớp | n | naive_bayes | svm | charcnn |
|---|---|---|---|---|
| banking_finance | 19 | F1 85.0 · R 17/19 [68.6–97.1] | F1 87.2 · R 17/19 [68.6–97.1] | F1 80.0 · R 16/19 [62.4–94.5] |
| gov_utility_services | 14 | F1 80.0 · R 12/14 [60.1–96.0] | F1 86.7 · R 13/14 [68.5–98.7] | F1 81.5 · R 11/14 [52.4–92.4] |
| delivery_logistics | 4 | F1 85.7 · R 3/4 [30.1–95.4] | F1 88.9 · R 4/4 [51.0–100.0] | F1 85.7 · R 3/4 [30.1–95.4] |
| job_task_scam | 8 | F1 93.3 · R 7/8 [52.9–97.8] | F1 93.3 · R 7/8 [52.9–97.8] | F1 85.7 · R 6/8 [40.9–92.9] |
| investment | 7 | F1 92.3 · R 6/7 [48.7–97.4] | F1 83.3 · R 5/7 [35.9–91.8] | F1 22.2 · R 1/7 [2.6–51.3] |
| loan_debt | 4 | F1 40.0 · R 1/4 [4.6–69.9] | F1 66.7 · R 2/4 [15.0–85.0] | F1 33.3 · R 1/4 [4.6–69.9] |
| prize_lottery | 15 | F1 84.8 · R 14/15 [70.2–98.8] | F1 87.5 · R 14/15 [70.2–98.8] | F1 71.0 · R 11/15 [48.0–89.1] |
| social_impersonation | 3 | F1 0.0 · R 0/3 [0.0–56.2] | F1 0.0 · R 0/3 [0.0–56.2] | F1 0.0 · R 0/3 [0.0–56.2] |
| other_scam | 10 | F1 90.9 · R 10/10 [72.2–100.0] | F1 90.9 · R 10/10 [72.2–100.0] | F1 64.5 · R 10/10 [72.2–100.0] |

## 4. Tin crawl thật – tập external (accuracy tầng 2, tầng 2 chạy riêng)

Khuôn = đã có / chưa có trong train tầng 2 (kể cả tin crawl đợt 1–2 đã đưa vào train).

| Model | Tất cả (n=9) | known template (n=2) | new template (n=7) |
|---|---|---|---|
| naive_bayes | 66.7 | 100.0 | 57.1 |
| svm | 66.7 | 100.0 | 57.1 |
| charcnn | 55.6 | 100.0 | 42.9 |

## 5. Chuỗi tầng 1 → tầng 2 trên tin crawl thật

Đúng = tầng 1 báo scam **và** tầng 2 đoán đúng loại. Tầng 1 để lọt thì tính là sai.

Tầng 1 bắt được 77.8% tin scam crawl.

| Model tầng 2 | Tầng 2 đúng khi tầng 1 cho qua | Cả chuỗi | known template | new template |
|---|---|---|---|---|
| naive_bayes | 71.4 | 55.6 | 100.0 | 42.9 |
| svm | 71.4 | 55.6 | 100.0 | 42.9 |
| charcnn | 57.1 | 44.4 | 100.0 | 28.6 |

## 6. File chi tiết

- `metrics_tier2.json`: mọi chỉ số, ma trận nhầm lẫn 9 lớp và mức nhóm
- `per_class.csv`: precision/recall/F1 từng lớp (validation, test)
- `crawl_predictions.csv`: dự đoán từng tin crawl (tầng 1 + mỗi model tầng 2)
- `top_features_<model>.csv`: từ/cụm từ đặc trưng nhất của từng lớp (kiểm tra lối tắt)
- `artifacts/tier2_vi/<model>/`: model, dự đoán, ảnh ma trận nhầm lẫn
