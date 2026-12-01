# Tầng 2 tiếng Anh – kết quả train và đánh giá

Sinh tự động bởi `scripts/train_tier2_en.py`. Số liệu là %, trừ cột số tin.

## 1. Dữ liệu

- **train / validation**: tin scam IMC25 thuộc phần train+validation của tầng 1, nhãn IMC25 + sửa bằng luật (`other_scam` → gov/prize khi luật khớp; 751 tin). Nhãn **có nhiễu**.
- **gold_test**: 110 tin IMC25 (phần test) do người rà 30/11 – tập test chính.
- **external_test**: 142 tin scam SmishX do người rà – nguồn khác, không có khuôn nào trùng train.
- **noisy_test**: phần còn lại của test IMC25, nhãn IMC25 – chỉ để so với gold (nhãn nhiễu làm điểm lệch bao nhiêu).

| label_level_1        |   train |   validation |   gold_test |   external_test |   noisy_test |
|:---------------------|--------:|-------------:|------------:|----------------:|-------------:|
| banking_finance      |    4625 |          826 |          21 |              48 |          815 |
| gov_utility_services |    2207 |          386 |          23 |               7 |          403 |
| delivery_logistics   |     836 |          147 |          19 |              43 |          150 |
| prize_lottery        |     377 |           67 |          24 |              12 |           57 |
| social_impersonation |     197 |           35 |          12 |               1 |           13 |
| other_scam           |    1916 |          331 |          11 |              31 |          335 |
| TOTAL                |   10158 |         1792 |         110 |             142 |         1773 |

**Chất lượng nhãn IMC25 (đo trên 150 tin đã rà):** 40/150 tin (27%) không phải scam hoặc không dùng được; trên 110 tin scam còn lại nhãn loại IMC25 đúng 90.9%, sau khi sửa bằng luật đúng 96.4% (luật sửa 8 tin, đúng 7).

## 2. So sánh model

**Quy tắc chọn: CV macro-F1 trung bình cao nhất (5 lượt, chia theo khuôn trên train+val)**; chênh < 1 độ lệch thì coi như ngang, chọn model đơn giản hơn. Gold, SmishX, noisy test và chuỗi chỉ để báo cáo.

| Model | CV macro-F1 (±std) | Val macro-F1 | Gold macro-F1 | Gold acc | Gold mức nhóm | SmishX macro-F1 | SmishX acc | Noisy test macro-F1 | Chuỗi T1→T2 (SmishX) |
|---|---|---|---|---|---|---|---|---|---|
| naive_bayes | 75.8 ± 1.7 | 72.2 | 73.8 | 79.1 | 66.9 | 58.8 | 78.9 | 77.1 | 71.1 |
| svm | 82.0 ± 1.2 | 79.2 | 83.7 | 87.3 | 80.5 | 56.3 | 72.5 | 80.0 | 64.1 |
| charcnn | 78.0 ± 0.9 | 76.2 | 83.2 | 87.3 | 79.8 | 52.3 | 65.5 | – | 59.2 |

**Model được chọn: `svm`**

Chuỗi: tầng 1 (SVM song ngữ) bắt được 86.6% tin scam SmishX; đúng = tầng 1 báo scam **và** tầng 2 đoán đúng loại.

## 3. F1 từng lớp trên gold test (recall k/n, khoảng tin cậy 95%)

| Lớp | n | naive_bayes | svm | charcnn |
|---|---|---|---|---|
| banking_finance | 21 | F1 89.4 · R 21/21 [84.5–100.0] | F1 90.9 · R 20/21 [77.3–99.2] | F1 93.0 · R 20/21 [77.3–99.2] |
| gov_utility_services | 23 | F1 81.6 · R 20/23 [67.9–95.5] | F1 86.4 · R 19/23 [62.9–93.0] | F1 83.3 · R 20/23 [67.9–95.5] |
| delivery_logistics | 19 | F1 95.0 · R 19/19 [83.2–100.0] | F1 97.4 · R 19/19 [83.2–100.0] | F1 97.4 · R 19/19 [83.2–100.0] |
| prize_lottery | 24 | F1 85.7 · R 18/24 [55.1–88.0] | F1 100.0 · R 24/24 [86.2–100.0] | F1 100.0 · R 24/24 [86.2–100.0] |
| social_impersonation | 12 | F1 58.8 · R 5/12 [19.3–68.0] | F1 73.7 · R 7/12 [32.0–80.7] | F1 80.0 · R 8/12 [39.1–86.2] |
| other_scam | 11 | F1 32.0 · R 4/11 [15.2–64.6] | F1 53.8 · R 7/11 [35.4–84.8] | F1 45.5 · R 5/11 [21.3–72.0] |

## 4. F1 từng lớp trên SmishX (recall k/n, khoảng tin cậy 95%)

| Lớp | n | naive_bayes | svm | charcnn |
|---|---|---|---|---|
| banking_finance | 48 | F1 83.7 · R 41/48 [72.8–92.8] | F1 78.7 · R 35/48 [59.0–83.4] | F1 75.6 · R 34/48 [56.8–81.8] |
| gov_utility_services | 7 | F1 57.1 · R 6/7 [48.7–97.4] | F1 54.5 · R 6/7 [48.7–97.4] | F1 42.9 · R 6/7 [48.7–97.4] |
| delivery_logistics | 43 | F1 89.7 · R 39/43 [78.4–96.3] | F1 82.2 · R 30/43 [54.9–81.4] | F1 76.1 · R 27/43 [47.9–75.6] |
| prize_lottery | 12 | F1 50.0 · R 4/12 [13.8–60.9] | F1 55.6 · R 5/12 [19.3–68.0] | F1 66.7 · R 6/12 [25.4–74.6] |
| social_impersonation | 1 | F1 0.0 · R 0/1 [0.0–79.3] | F1 0.0 · R 0/1 [0.0–79.3] | F1 0.0 · R 0/1 [0.0–79.3] |
| other_scam | 31 | F1 72.1 · R 22/31 [53.4–83.9] | F1 66.7 · R 27/31 [71.1–94.9] | F1 52.6 · R 20/31 [46.9–78.9] |

Lớp có n < 10 (SmishX: social, gov) chỉ để tham khảo – khoảng tin cậy rất rộng.

## 5. File chi tiết

- `metrics_tier2_en.json`: mọi chỉ số, ma trận nhầm lẫn 6 lớp và mức nhóm
- `per_class.csv`: precision/recall/F1 từng lớp (gold, SmishX)
- `predictions.csv`: dự đoán từng tin gold + SmishX (kèm tầng 1)
- `top_features_<model>.csv`: từ đặc trưng nhất của từng lớp (kiểm tra lối tắt)
- `artifacts/tier2_en/<model>/`, `artifacts/tier2_en/final/model.joblib` (model cho predict_pipeline)
