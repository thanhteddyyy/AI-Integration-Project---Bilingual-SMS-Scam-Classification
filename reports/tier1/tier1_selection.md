# Tầng 1 – so sánh NB / SVM / CharCNN

Quy tắc chọn (cố định trước): **F2 lớp scam cao nhất trên validation**, hòa thì macro-F1. Test / external chỉ để báo cáo.

## Tiếng Việt (`vietnamese_balanced`)

| Mô hình | Val F2 scam | Test P / R / F2 scam | Test MCC | External: recall scam | External: báo nhầm |
|---|---|---|---|---|---|
| Naive Bayes | 79.6 | 78.9 / 68.3 / 70.2 | 0.558 | VI crawl 59.1 | vie_sms 1.4 |
| **Linear SVM ✅** | 92.1 | 82.0 / 70.2 / 72.3 | 0.498 | VI crawl 86.4 | vie_sms 0.1 |
| CharCNN | 84.8 | 66.4 / 70.2 / 69.4 | 0.490 | VI crawl 45.5 | vie_sms 0.6 |

## Tiếng Anh (`english_balanced`)

| Mô hình | Val F2 scam | Test P / R / F2 scam | Test MCC | External: recall scam | External: báo nhầm |
|---|---|---|---|---|---|
| Naive Bayes | 91.8 | 96.4 / 88.4 / 89.9 | 0.765 | SmishX 77.3 | SmishX 9.5 |
| **Linear SVM ✅** | 93.8 | 96.2 / 92.1 / 92.9 | 0.813 | SmishX 84.0 | SmishX 9.7 |
| CharCNN | 92.6 | 95.4 / 91.7 / 92.4 | 0.798 | SmishX 81.0 | SmishX 9.5 |

## Song ngữ (`bilingual`)

| Mô hình | Val F2 scam | Test P / R / F2 scam | Test MCC | External: recall scam | External: báo nhầm |
|---|---|---|---|---|---|
| Naive Bayes | 92.3 | 95.2 / 87.7 / 89.1 | 0.749 | VI crawl 13.6, SmishX 77.9 | vie_sms 2.3, SmishX 11.0 |
| **Linear SVM ✅** | 93.6 | 95.3 / 91.1 / 91.9 | 0.776 | VI crawl 86.4, SmishX 84.7 | vie_sms 1.0, SmishX 9.9 |
| CharCNN | 92.9 | 91.2 / 92.2 / 92.0 | 0.745 | VI crawl 59.1, SmishX 84.7 | vie_sms 3.2, SmishX 13.4 |

## Kết luận tầng 1

- Tiếng Việt: **Linear SVM** (val F2 scam 92.1)
- Tiếng Anh: **Linear SVM** (val F2 scam 93.8)
- Song ngữ: **Linear SVM** (val F2 scam 93.6)

Đơn vị: %. External VI crawl = tập sạch (SMS, khuôn mới); chi tiết tập đầy đủ ở `reports/vi_crawl_full/`.
