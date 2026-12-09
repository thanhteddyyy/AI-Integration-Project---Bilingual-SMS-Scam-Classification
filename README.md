# Phát hiện tin nhắn lừa đảo song ngữ Việt–Anh (Bilingual SMS Scam Classification)

Đồ án tổng hợp hướng Trí tuệ nhân tạo – HK261. **Trạng thái (02/12/2026): đã chốt toàn bộ pipeline và mô hình ở cả hai tầng (Tầng 1 song ngữ, Nhận diện ngôn ngữ, Tầng 2 tiếng Việt 9 loại, Tầng 2 tiếng Anh 6 loại).**

Nhập một tin nhắn tiếng Việt hoặc tiếng Anh, hệ thống trả lời:
1. Tin **bình thường** (`legitimate`), **rác / quảng cáo** (`spam`) hay **lừa đảo** (`scam`);
2. nếu là lừa đảo: thuộc **loại lừa đảo nào** (**9 loại** với tiếng Việt, **6 loại** với tiếng Anh), kèm lời khuyên;
3. các từ khiến mô hình nghi ngờ, mức độ chắc chắn (`label_margin`), và cảnh báo bằng luật khi tin yêu cầu chuyển / mượn tiền.

Toàn bộ mô hình được **train từ đầu** trên dữ liệu của đồ án (không dùng API, không dùng model train sẵn, không dùng dữ liệu do LLM sinh).

---

## 1. Pipeline đã chốt

```text
Tin nhắn
   │  làm sạch (Unicode NFC, HTML, khoảng trắng)
   │  che thông tin nhạy cảm: tiếng Việt → [MONEY] [NUMBER] [NAME]… (giữ đường link); tiếng Anh → <URL> <PHONE>…
   ▼
Nhận diện ngôn ngữ  ── Naive Bayes trên cụm 1–3 ký tự (vi / en, kể cả tiếng Việt không dấu)
   ▼
TẦNG 1 ── Linear SVM song ngữ: legitimate / spam / scam ──► legitimate, spam: dừng
   │ scam
   ├── tiếng Việt ─► TẦNG 2 VI ── Linear SVM: 1 trong 9 loại lừa đảo → nhóm định nghĩa → lời khuyên
   └── tiếng Anh  ─► TẦNG 2 EN ── Linear SVM: 1 trong 6 loại lừa đảo → nhóm định nghĩa → lời khuyên
   ▼
Kết quả: nhãn, loại lừa đảo, nhóm, lời khuyên, từ đặc trưng, margin (độ chắc chắn), cảnh báo chuyển/mượn tiền (luật)
```

| Thành phần | Mô hình chốt | Quy tắc chọn (cố định trước khi xem kết quả) |
|---|---|---|
| Nhận diện ngôn ngữ (`vi` / `en`) | Naive Bayes cụm ký tự 1–3 | – |
| Tầng 1 (`legitimate` / `spam` / `scam`) | **Linear SVM song ngữ** | F2 lớp scam cao nhất trên validation (bỏ sót lừa đảo nguy hiểm hơn báo nhầm) |
| Tầng 2 tiếng Việt (9 loại lừa đảo) | **Linear SVM** | Macro-F1 trung bình CV 5 lượt chia theo khuôn (mọi loại quan trọng như nhau) |
| Tầng 2 tiếng Anh (6 loại lừa đảo) | **Linear SVM** | Macro-F1 trung bình CV 5 lượt chia theo khuôn (giống tầng 2 tiếng Việt) |
| Cảnh báo chuyển / mượn tiền | Luật (regex), **không đổi nhãn** | Lừa đảo giọng người quen không phân biệt được chỉ từ chữ |

Ở mỗi tầng đều so sánh 3 mô hình: **Naive Bayes**, **Linear SVM** và **CharCNN** (mạng tích chập mức ký tự tự cài bằng PyTorch, theo Zhang và cộng sự 2015). **Linear SVM thắng ở tất cả các tầng cần chọn**; đồng thời nhẹ và triển khai demo không cần PyTorch/GPU.

---

## 2. Trạng thái (02/12/2026)

| Phần | Trạng thái |
|---|---|
| Dữ liệu: gán nhãn lại, chia theo khuôn, chống rò rỉ, tin thật crawl 3 đợt | ✅ Đã chốt |
| Nhận diện ngôn ngữ + `predict_pipeline` (ghép cả hệ thống) | ✅ Đã chốt (test 99,50%) |
| Tầng 1: NB / SVM / CharCNN × 3 thiết lập (Việt, Anh, song ngữ) | ✅ Chốt SVM song ngữ (Colab 28/11) |
| Tầng 2 tiếng Việt: NB / SVM / CharCNN, 9 loại lừa đảo | ✅ Chốt SVM (Colab 28/11) |
| Tầng 2 tiếng Anh: NB / SVM / CharCNN, 6 loại, rà tay 110 gold + 142 SmishX | ✅ Chốt SVM (Colab 30/11) |
| Phân tích lỗi (tầng 1, tầng 2 VI/EN) | ✅ `docs/PHAN_TICH_LOI.md`, `reports/tier2_en/summary.md` |
| Notebook Colab chạy lại cả 2 tầng | ✅ `notebooks/colab_tier1_tier2.ipynb`, `notebooks/colab_tier2_en.ipynb` |
| Gói demo cho giao diện (`demo_bundle.zip`) | ✅ Lõi dự đoán xong (hỗ trợ cả tầng 2 EN nếu có model) |
| Giao diện demo (Gradio) | ⬜ Đang làm (`demo/README.md`) |
| Báo cáo LaTeX (`report/`) | ⬜ Đã dựng khung sườn, đang viết (phân công: `docs/TONG_QUAN_DU_AN.md`) |
| Slide thuyết trình | ⬜ Chưa làm |

---

## 3. Kết quả chính (bản chính thức: Colab 28/11 và 30/11)

**Nhận diện ngôn ngữ (`vi` / `en`)**
- Validation (3.886 tin): Accuracy **99,64%** (tiếng Việt bỏ dấu 97,89%)
- Test (3.394 tin): Accuracy **99,50%** (tiếng Việt bỏ dấu **97,52%**, tin ngắn ≤ 30 ký tự **96,74%**)
- External (3.915 tin): Accuracy **95,73%** (SmishX 98,73%, VI crawl 100%, `vie_sms_holdout` 94,63%)

**Tầng 1 – SVM song ngữ (Colab 28/11)**

| Đo gì | Kết quả |
|---|---|
| Validation / test: F2 lớp scam | 93,6 / 91,9 |
| Tin lừa đảo **SMS tiếng Việt thật** (crawl báo chí, 3 đợt) | **35/39 (90%)** |
| Tin lừa đảo **Zalo / Messenger** thật | 2/14 – điểm yếu chính |
| Báo nhầm tin tiếng Việt thật (`vie_sms`, 2.870 tin) | 1,0% |
| SmishX (tiếng Anh thật): bắt được / báo nhầm | 84,7% / 9,9% |

| Thiết lập (val F2 scam) | Naive Bayes | **SVM** | CharCNN |
|---|---|---|---|
| Tiếng Việt / Tiếng Anh / Song ngữ | 79,6 / 91,8 / 92,3 | **92,1 / 93,8 / 93,6** | 84,8 / 92,6 / 92,9 |

**Tầng 2 tiếng Việt – 9 loại lừa đảo (Colab 28/11)**

| Model | CV macro-F1 (chọn) | Test macro-F1 | Tin thật đợt 3 | Cả chuỗi tầng 1 → 2 |
|---|---|---|---|---|
| Naive Bayes | 70,2 ± 4,5 | 72,5 | 6/9 | 5/9 |
| **SVM** | **79,5 ± 4,6** | **76,1** | 6/9 | 5/9 |
| CharCNN | 61,9 ± 8,1 | 58,2 | 5/9 | 4/9 |

**Tầng 2 tiếng Anh – 6 loại lừa đảo (Colab 30/11)**

| Model | CV macro-F1 (chọn) | Gold macro-F1 / acc | Noisy test macro-F1 | SmishX macro-F1 / acc | Chuỗi T1 → T2 (SmishX) |
|---|---|---|---|---|---|
| Naive Bayes | 75,8 ± 1,7 | 73,8 / 79,1 | 77,1 | **58,8 / 78,9** | **71,1** |
| **SVM** | **82,0 ± 1,2** | **83,7 / 87,3** | **80,0** | 56,3 / 72,5 | 64,1 |
| CharCNN | 78,0 ± 0,9 | 83,2 / 87,3 | – | 52,3 / 65,5 | 59,2 |

> Ghi chú Tầng 2 EN: trên SmishX, lớp `social_impersonation` chỉ có 1 mẫu (0/1) kéo macro-F1 xuống (bỏ lớp này SVM đạt 67,5%). NB đạt cao hơn trên SmishX nhưng vẫn giữ SVM theo quy tắc CV đã chốt trước. Trên 150 tin IMC25 rà tay: 27% không phải scam/không dùng được; trên 110 tin scam còn lại, nhãn gốc IMC25 đúng 90,9%, sau luật sửa đạt 96,4%.

Chi tiết: `reports/langid/summary.md`, `reports/tier1/tier1_selection.md`, `reports/tier2_vi/summary.md`, `reports/tier2_en/summary.md`, `reports/error_analysis/summary.md`.

**Giới hạn chính:** lừa đảo giọng cá nhân / qua chat gần như không bắt được (nội dung giống tin người quen thật); tin lừa đảo không có link khó bắt hơn; scam tiếng Việt để train chỉ từ một nguồn (tập Tuấn) và loại scam tiếng Anh chỉ từ một nguồn (IMC25); tin thật tiếng Việt còn ít (khoảng tin cậy rộng).

---

## 4. Dữ liệu

### 4.1 Nguồn và vai trò

| Nguồn | File (`data/raw/`) | Ngôn ngữ | Vai trò |
|---|---|---|---|
| Tập **SpamScam** của Tuấn | `train_dataset_spamscam_v3.csv`, `test_dataset_spamscam_v3.csv` | Việt | **Tập chính tiếng Việt**: ham / spam / scam + loại lừa đảo; nguồn chính của tầng 2 VI |
| **vie-spam-sms** (2015) | `vie_sms_corpus_dev_v3.csv`, `vie_sms_corpus_holdout_v3.csv` | Việt | Tin thật: phần dev vào train (chữa lối tắt "có dấu = scam"), phần holdout làm external |
| **IMC25** (Fishing for Smishing) | `final_dataset_output.csv` | Anh | **Tập chính tiếng Anh** (chủ yếu tin lừa đảo, kèm nhãn loại cho tầng 2 EN) |
| **SMS Phishing Dataset** | `Dataset_5971.csv` | Anh | Bổ sung tin bình thường (IMC25 chỉ có khoảng 200 tin bình thường) |
| **SmishX** | `dataset.csv` | Anh | **Chỉ chấm** (external), không train |
| **Crawl báo chí** (3 đợt, người duyệt 100%) | `vi_crawl_*.csv` | Việt | Đợt 1–2: chấm tầng 1 + thêm vào train tầng 2 VI; đợt 3: external của tầng 2 VI |

Mỗi quyết định gán nhãn được lưu trong `data/review/` (file duyệt, danh sách đổi nhãn, tin bị loại). Chuẩn gán nhãn: `definition_of_ham_spam_scam.md`.

### 4.2 Các bước xử lý chính
- **Gán nhãn lại:** rà tay toàn bộ nhãn tiếng Việt (bản v3); rà 711 tin tiếng Anh nghi sai (524 tin đổi nhãn hoặc loại); rà tay 150 tin IMC25 (còn 110 gold test) + 163 tin SmishX (còn 142 external) cho tầng 2 tiếng Anh.
- **Chống rò rỉ:** gộp tin trùng / gần trùng (SimHash + Union-Find), chia train/val/test **theo khuôn tin** (Jaccard cụm 3 từ ≥ 0,5). Trước khi sửa, 80% tin scam test có "anh em" trong train.
- **Chống lối tắt:** thêm tin cá nhân thật → báo nhầm tin thật giảm 24% → 0,1% (mô hình VI) / 1,0% (song ngữ).
- **Cân bằng:** giữ toàn bộ dữ liệu thật + `class_weight=balanced`; augment có kiểm soát chỉ cho train tiếng Việt.
- **Che thông tin:** số tiền / SĐT / tên → `[MONEY]`, `[NUMBER]`, `[NAME]`…; giữ đường link (tên miền là dấu hiệu). Lý do và căn cứ: `docs/TU_LIEU_CHE_THONG_TIN.md`.

### 4.3 Quy mô dữ liệu đã chốt

| Thiết lập | Train | Validation | Test | External |
|---|---|---|---|---|
| Tiếng Việt (`data/processed_vi_balanced/`) | 4.899 | 712 | 565 | 2.896 |
| Tiếng Anh (`data/processed_en_balanced/`) | 8.120 | 3.175 | 2.829 | 1.023 |
| **Song ngữ – tầng 1** (`data/processed_bilingual/`) | **13.018** | 3.886 | 3.394 | 3.917 |
| **Tầng 2 tiếng Việt** (`data/processed_tier2_vi/`) | 438 | 86 | 84 | 9 |
| **Tầng 2 tiếng Anh** (`data/processed_tier2_en/`) | 10.158 | 1.792 | 110 (gold) + 1.773 (noisy) | 142 (SmishX) |

- **9 loại lừa đảo tầng 2 tiếng Việt:** `banking_finance`, `gov_utility_services`, `delivery_logistics` (giả mạo tổ chức) · `job_task_scam`, `investment`, `loan_debt` (tài chính & việc làm ảo) · `prize_lottery` (trúng thưởng) · `social_impersonation`, `other_scam` (mở rộng).
- **6 loại lừa đảo tầng 2 tiếng Anh:** `banking_finance`, `gov_utility_services`, `delivery_logistics`, `prize_lottery`, `social_impersonation`, `other_scam`.

---

## 5. Cấu trúc thư mục

```text
configs/                    Cấu hình YAML: bilingual, vietnamese_balanced, english_balanced (tầng 1); tier2_vietnamese, tier2_english (tầng 2)
data/raw/                   Dữ liệu gốc + tin crawl đã duyệt (chi tiết: data/raw/README.md)
data/review/                Mọi quyết định gán nhãn (file duyệt, overrides)
data/processed_*/           Dữ liệu đã xử lý, đã chia tập – dùng để train
src/scam_baseline/
  data/                     Adapter từng nguồn, làm sạch, che thông tin, gộp trùng (SimHash, Union-Find), chia theo khuôn, luật EN
  models/                   Naive Bayes, Linear SVM (TF-IDF từ + ký tự), CharCNN (PyTorch)
  tier2.py                  Dữ liệu + đánh giá tầng 2
  langid.py                 Nhận diện ngôn ngữ
  predict.py                ScamDetector / predict_pipeline – ghép cả hệ thống
  evaluation.py, cli.py     Độ đo (F2, macro-F1, MCC, Wilson CI…), dòng lệnh
scripts/                    Train tầng 2 (VI/EN), nhận diện ngôn ngữ, so sánh mô hình, chấm tin thật, phân tích lỗi, đóng gói Colab/demo
notebooks/                  colab_tier1_tier2.ipynb (Tầng 1 + Tầng 2 VI), colab_tier2_en.ipynb (Tầng 2 EN), crawl_vi_scam_kaggle.ipynb
demo/README.md              Đặc tả giao diện dữ liệu trả về cho người làm demo Gradio
docs/                       Tổng quan dự án, nhật ký, phân tích lỗi, sườn báo cáo & phân công
report/                     Khung LaTeX báo cáo đồ án (main.tex, Contents/, Intro/, Outro/)
reports/                    Số liệu & báo cáo tổng hợp chính thức đã chốt
tests/                      39 unit test trong 10 file (pytest)
artifacts/                  Model & ảnh ma trận nhầm lẫn sinh ra khi train (không vào git)
```

---

## 6. Cài đặt

Python **3.11** (khuyến nghị). Trên Windows dùng `py -3.11`.

```powershell
py -3.11 -m pip install -e ".[deep]"        # có PyTorch cho CharCNN; bỏ [deep] nếu chỉ cần NB / SVM
py -3.11 -m pip install scikit-learn==1.9.1 # model lưu bằng joblib chỉ nạp được với đúng phiên bản đã train
$env:PYTHONPATH = "src"                     # PowerShell; Linux/macOS: export PYTHONPATH=src
```

---

## 7. Cách dùng

### 7.1 Thử hệ thống với một tin nhắn (cần model trong `artifacts/`)

```powershell
py -3.11 scripts/try_pipeline.py --text "Vietcombank thong bao: tai khoan bi tam khoa, xac minh tai vcb-xacminh.top"
py -3.11 scripts/try_pipeline.py            # chế độ hỏi đáp
```

```python
from scam_baseline.predict import predict_pipeline
r = predict_pipeline("Ho so vay 50 trieu da duyet, vui long nop phi bao hiem 2 trieu de giai ngan")
print(r["label"], r["scam_type"], r["label_margin"], r["advice"], r["warnings"])
```

Các khóa của kết quả: `demo/README.md`. Margin < 0,3 nghĩa là mô hình phân vân (khi đó chỉ đúng khoảng 50%).

### 7.2 Chạy lại trên Google Colab (cách khuyến nghị)

**Tầng 1 + Tầng 2 tiếng Việt:**
```powershell
py -3.11 scripts/make_colab_notebook.py   # sinh notebooks/colab_tier1_tier2.ipynb
py -3.11 scripts/package_for_colab.py     # tạo bilingual-scam-colab.zip ở thư mục gốc
```
Trên Colab: mở `notebooks/colab_tier1_tier2.ipynb` → `Runtime → T4 GPU` → kéo thả zip vào thanh Files → `Run all` (20–35 phút) → tải về `colab_results.zip`.

**Tầng 2 tiếng Anh:**
```powershell
py -3.11 scripts/prepare_colab_tier2_en.py  # sinh notebooks/colab_tier2_en.ipynb + tier2-en-colab.zip
```

### 7.3 Chạy trên máy

```powershell
# Tầng 1: 3 mô hình × 3 thiết lập, rồi chọn mô hình
py -3.11 -m scam_baseline.cli --config configs/bilingual.yaml train --models nb svm charcnn
py -3.11 -m scam_baseline.cli --config configs/vietnamese_balanced.yaml train --models nb svm charcnn
py -3.11 -m scam_baseline.cli --config configs/english_balanced.yaml train --models nb svm charcnn
py -3.11 scripts/compare_tier1.py                      # → reports/tier1/tier1_selection.md

# Tầng 1 trên tin lừa đảo tiếng Việt thật (không train lại)
py -3.11 scripts/score_vi_crawl_full.py                # đợt 1–2 → reports/vi_crawl_full/
py -3.11 scripts/score_vi_crawl_full.py --input data/raw/vi_crawl_tier2_external.csv --out-dir reports/vi_crawl_run3

# Tầng 2 tiếng Việt và tiếng Anh
py -3.11 scripts/train_tier2.py                        # → reports/tier2_vi/summary.md, artifacts/tier2_vi/final/
py -3.11 scripts/train_tier2_en.py                     # → reports/tier2_en/summary.md, artifacts/tier2_en/final/

# Nhận diện ngôn ngữ, phân tích lỗi
py -3.11 scripts/train_langid.py
py -3.11 scripts/error_analysis.py                     # → reports/error_analysis/summary.md
```

### 7.4 Gói demo cho giao diện

```powershell
py -3.11 scripts/package_demo.py   # → demo_bundle/ + demo_bundle.zip (3 model bắt buộc + tầng 2 EN nếu có, không cần PyTorch)
```

### 7.5 Test

```powershell
py -3.11 -m pytest -q              # 39 test
```

### 7.6 Tạo lại dữ liệu đã xử lý từ dữ liệu gốc (nâng cao)
Dữ liệu trong `data/processed_*/` đã có sẵn trong repo. Muốn tạo lại từ `data/raw/` + `data/review/`, chạy theo thứ tự:
áp nhãn v3 (`apply_vi_labels_v3.py`) → dựng tập crawl (`build_vi_crawl_external.py`) → `prepare` từng thiết lập → `balance_datasets.py` → `merge_bilingual.py` → `build_tier2_en_data.py`. Chi tiết và lưu ý xem `docs/NHAT_KY_TANG2.md` mục 6 và `docs/HANDOFF_xu_ly_du_lieu_tieng_viet.md`.

---

## 8. Tài liệu

| File | Nội dung |
|---|---|
| `docs/TONG_QUAN_DU_AN.md` | **Tài liệu tổng hợp mới nhất (30/11)**: bức tranh toàn hệ thống, nhật ký mốc thời gian, phân công viết báo cáo LaTeX |
| `docs/TONG_KET_TIEN_DO.md` | Nhật ký tiến độ chi tiết, quyết định thực nghiệm và các giới hạn cần nêu |
| `docs/NHAT_KY_THAY_DOI_DU_LIEU.md` | Mọi thay đổi dữ liệu và lý do |
| `docs/NHAT_KY_TANG2.md` | Tầng 2 tiếng Việt: danh sách lớp, quyết định, tư liệu báo cáo (mục 7) |
| `docs/HUONG_DAN_RA_TANG2_EN.md` | Hướng dẫn rà nhãn tầng 2 tiếng Anh (gold test & SmishX) |
| `docs/PHAN_TICH_LOI.md` | Phân tích lỗi chi tiết, bảng tóm tắt cho báo cáo |
| `docs/TU_LIEU_CHE_THONG_TIN.md` | Vì sao che `[MONEY]`, `[NAME]`; căn cứ; câu trả lời khi bảo vệ |
| `docs/GIAI_THICH_TANG2_VA_META_FEATURES.md` | Lý do từng lớp tầng 2; vì sao không dùng meta-features |
| `docs/rerank_experiment.md` | Thí nghiệm ghép SVM + CharCNN ở tầng 1 (không hơn SVM đơn) |
| `docs/HANDOFF_xu_ly_du_lieu_tieng_viet.md` | Chi tiết kỹ thuật xử lý dữ liệu tiếng Việt |
| `docs/huong_dan_crawl_vi_scam.md` | Hướng dẫn crawl tin lừa đảo từ báo chí |
| `docs/SUON_BAO_CAO.md` | Sườn báo cáo đồ án chi tiết từng chương |
| `definition_of_ham_spam_scam.md` | Định nghĩa chuẩn ham / spam / scam và các loại lừa đảo |
| `demo/README.md` | Giao diện dữ liệu cho người làm demo |
| `data/raw/README.md` | Mô tả các file dữ liệu gốc trong `data/raw/` |
