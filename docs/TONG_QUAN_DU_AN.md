# Tổng quan dự án – Phân loại tin nhắn SMS lừa đảo song ngữ

Cập nhật: **03/12/2026** · Nhánh: `bilingual-meta-features`

Tài liệu này dành cho thành viên nhóm cần nắm lại toàn bộ dự án trước khi viết báo cáo: dự án làm gì, đã làm những gì theo
thứ tự thời gian, kết quả ra sao, số liệu nằm ở đâu, và ai viết phần nào của báo cáo. Chi tiết kỹ thuật vẫn nằm ở các tài liệu
riêng, được liệt kê ở [mục 8](#8-đọc-tài-liệu-nào-khi-viết-mục-nào).

---

## 1. Dự án làm gì (một đoạn)

Người dùng nhập một tin nhắn **tiếng Việt hoặc tiếng Anh**. Hệ thống trả lời tin đó là **bình thường** (`legitimate`),
**rác/quảng cáo** (`spam`) hay **lừa đảo** (`scam`). Nếu là lừa đảo, hệ thống cho biết **thuộc loại lừa đảo nào** (giả mạo ngân hàng,
giả mạo cơ quan nhà nước, giao hàng, trúng thưởng…), kèm lời khuyên, các từ khiến mô hình nghi ngờ và mức độ chắc chắn.
Mọi mô hình đều **tự train từ đầu** trên dữ liệu của nhóm: không gọi API, không dùng model train sẵn, không dùng dữ liệu do LLM sinh.

---

## 2. Hệ thống hoàn chỉnh

```text
Tin nhắn
   │  làm sạch (Unicode, HTML, khoảng trắng); che số tiền / SĐT / STK → [MONEY] [NUMBER]…; giữ nguyên đường link
   ▼
Nhận diện ngôn ngữ ── Naive Bayes trên cụm 1–3 ký tự (vi / en, nhận cả tiếng Việt không dấu)
   ▼
TẦNG 1 ── Linear SVM song ngữ: legitimate / spam / scam ──► legitimate, spam: dừng
   │ scam
   ├── tiếng Việt ─► TẦNG 2 VI ── Linear SVM: 1 trong 9 loại lừa đảo
   └── tiếng Anh  ─► TẦNG 2 EN ── Linear SVM: 1 trong 6 loại lừa đảo   (mới, 30/11)
   ▼
Kết quả: nhãn, loại lừa đảo, nhóm theo định nghĩa, lời khuyên, từ đặc trưng, margin, cảnh báo chuyển/mượn tiền (luật)
```

| Thành phần | Mô hình chốt | Chọn theo tiêu chí gì (chốt trước khi xem kết quả test) |
|---|---|---|
| Nhận diện ngôn ngữ | Naive Bayes, cụm ký tự 1–3 | – |
| Tầng 1 (ham / spam / scam) | **Linear SVM song ngữ** | **F2 của lớp scam** cao nhất trên validation (bỏ sót lừa đảo nguy hiểm hơn báo nhầm) |
| Tầng 2 tiếng Việt (9 lớp) | **Linear SVM** | **Macro-F1 trung bình CV 5 lượt chia theo khuôn** (mọi loại quan trọng như nhau) |
| Tầng 2 tiếng Anh (6 lớp) | **Linear SVM** | Giống tầng 2 tiếng Việt |
| Cảnh báo chuyển / mượn tiền | Luật (regex), **không đổi nhãn** | Lừa đảo giọng người quen không phân biệt được chỉ từ chữ |

Ở mỗi tầng nhóm đều so sánh 3 mô hình: **Naive Bayes** (xác suất), **Linear SVM** (TF-IDF n-gram từ + n-gram ký tự) và
**CharCNN** (mạng tích chập mức ký tự, tự cài bằng PyTorch). **SVM đứng đầu theo tiêu chí chọn ở cả tầng 1, tầng 2 Việt và tầng 2 Anh**,
nhưng không thắng mọi phép đo (xem mục 5.6).

---

## 3. Nhật ký theo thời gian

| Thời gian | Việc đã làm | Kết quả / quyết định |
|---|---|---|
| 30/9 – 5/10 | Tìm và tải dữ liệu: IMC25, SmishX, SMS Phishing Dataset (tiếng Anh); tập SpamScam của Tuấn, vie-spam-sms (tiếng Việt). Dựng codebase đầu tiên | Commit đầu 5/10 |
| 28/10 | Cập nhật dữ liệu tiếng Việt, train thử | Báo cáo tiến độ giữa kỳ |
| 31/10 | Kiểm tra toàn pipeline song ngữ: phát hiện **rò rỉ dữ liệu** (tin gần trùng nằm cả ở train lẫn test), thử meta-features | Meta-features cuối cùng **không dùng** (`GIAI_THICH_TANG2_VA_META_FEATURES.md`) |
| 24–25/11 | **Gán nhãn lại toàn bộ tiếng Việt** theo `definition_of_ham_spam_scam.md` (bản v3). Rà 711 tin tiếng Anh nghi sai (524 đổi nhãn hoặc loại). **Chia tập theo khuôn tin** để chống rò rỉ. Sửa **lối tắt "có dấu = scam"** | Trước đó 80% tin scam test có "anh em" trong train, sau khi sửa còn 0. Tỉ lệ báo nhầm tin thật từ 24% xuống 0,1% |
| 25–26/11 | **Crawl tin lừa đảo tiếng Việt thật** từ báo chí (đợt 1–2), người duyệt 100% | Có tập tin thật để chấm |
| 26/11 | **Tầng 1:** train NB / SVM / CharCNN × 3 thiết lập (Việt, Anh, song ngữ) trên Kaggle. Thử ghép SVM + CharCNN (rerank) | **Chốt SVM song ngữ.** Rerank không hơn SVM đơn |
| 27/11 | **Tầng 2 tiếng Việt:** chốt 9 lớp, chia tập riêng theo khuôn, chọn model bằng CV. **Nhận diện ngôn ngữ.** `predict_pipeline` ghép cả hệ thống, gói demo | **Chốt SVM** (CV 79,5 ± 4,6). Nhận diện ngôn ngữ đạt 99,5% trên test |
| 28/11 | Crawl đợt 3 (tin thật cho tầng 2), **phân tích lỗi**, notebook Colab chạy lại cả 2 tầng | **Lần chạy Colab 28/11 là kết quả chính thức** (SVM/NB trùng 100% với bản chạy trên máy) |
| 29/11 | Lên kế hoạch tầng 2 tiếng Anh: vấn đề là **nhãn IMC25 chưa đáng tin** | Chốt 6 lớp; train trên nhãn IMC25, rà tay một tập vàng để chấm |
| 30/11 | Rà tay 150 tin IMC25 + 163 tin SmishX. Train tầng 2 tiếng Anh trên Colab. Dựng sườn báo cáo LaTeX (`report/`) | **Chốt SVM** (CV 82,0 ± 1,2; gold 83,7). Còn 110 tin vàng + 142 tin SmishX |
| 03/12 | Rà 200 tin test tiếng Anh (AI đề xuất, một thành viên xem và đồng ý). Thử SVM chỉ từ / chỉ ký tự / cả hai. Viết hướng dẫn UI, đóng gói lại demo, dọn repo | Điểm tiếng Anh cũ lạc quan; giữ mô hình, nêu là hạn chế (mục 5.6) |

---

## 4. Dữ liệu

### 4.1 Các nguồn

| Nguồn | Ngôn ngữ | Vai trò |
|---|---|---|
| **SpamScam (tập của Tuấn)** | Việt | Tập chính tiếng Việt: ham/spam/scam + loại lừa đảo. Nguồn duy nhất của tầng 2 tiếng Việt |
| **vie-spam-sms** (2015) | Việt | Tin thật của người dùng: phần dev vào train (chữa lối tắt "có dấu = scam"), phần holdout làm tập external |
| **Crawl báo chí** (3 đợt) | Việt | Tin lừa đảo thật. Đợt 1–2: chấm tầng 1 + thêm vào train tầng 2. Đợt 3: external của tầng 2 |
| **IMC25** | Anh | Tập chính tiếng Anh (gần như toàn tin lừa đảo, có sẵn nhãn loại nhưng có nhiễu) |
| **SMS Phishing Dataset** | Anh | Bổ sung tin bình thường (IMC25 chỉ có khoảng 200 tin bình thường) |
| **SmishX** | Anh | **Chỉ dùng để chấm** (external), không bao giờ train |

### 4.2 Các bước xử lý quan trọng (đây là phần "đóng góp" nên nhấn mạnh trong báo cáo)
1. **Gán nhãn lại** theo một chuẩn chung (`definition_of_ham_spam_scam.md`). Mọi quyết định được lưu trong `data/review/`.
2. **Gộp trùng và chia theo khuôn tin:** SimHash + Union-Find gom các tin gần giống nhau vào một "họ" (Jaccard cụm 3 từ ≥ 0,5).
   Cả họ chỉ nằm ở một trong ba tập train/val/test, nhờ vậy mô hình không được chấm trên tin nó đã "thấy".
3. **Chống lối tắt:** thêm tin cá nhân thật để mô hình không học kiểu "tiếng Việt có dấu = lừa đảo".
4. **Che thông tin:** số tiền, SĐT, tên → `[MONEY]`, `[NUMBER]`, `[NAME]`. **Giữ nguyên đường link**, vì tên miền lạ là dấu hiệu lừa đảo
   (`TU_LIEU_CHE_THONG_TIN.md`).
5. **Cân bằng:** giữ toàn bộ dữ liệu thật, dùng `class_weight=balanced`; augment có kiểm soát chỉ cho train tiếng Việt.

### 4.3 Quy mô đã chốt

| Thiết lập | Train | Validation | Test | External |
|---|---|---|---|---|
| Tầng 1 song ngữ | 13.018 | 3.886 | 3.394 | 3.917 |
| Tầng 2 tiếng Việt | 438 | 86 | 84 | 9 (crawl đợt 3) |
| Tầng 2 tiếng Anh | 10.158 | 1.792 | 110 (gold) + 1.773 (noisy) | 142 (SmishX) |

### 4.4 Danh sách lớp tầng 2

| Tiếng Việt (9 lớp) | Tiếng Anh (6 lớp) | Nhóm theo định nghĩa |
|---|---|---|
| banking_finance, gov_utility_services, delivery_logistics | giống tiếng Việt | Giả mạo tổ chức/thương hiệu |
| job_task_scam, investment, loan_debt | – (IMC25 không có dữ liệu) | Tài chính & việc làm ảo |
| prize_lottery | prize_lottery | Trúng thưởng |
| social_impersonation, other_scam | social_impersonation, other_scam | Mở rộng |

**Nguyên tắc gán loại:** phân loại theo **đơn vị bị giả mạo (người gửi giả danh ai)**, không theo thương hiệu nào đó được nhắc trong tin.

---

## 5. Kết quả chính (số chính thức)

### 5.1 Tầng 1 – SVM song ngữ

| Đo gì | Kết quả |
|---|---|
| F2 lớp scam: validation / test | 93,6 / 91,9 |
| Bắt lừa đảo SMS tiếng Việt thật (crawl) | 35/39 (90%) |
| Bắt lừa đảo Zalo/Messenger thật | 2/14 (điểm yếu chính) |
| Báo nhầm tin tiếng Việt thật (2.870 tin) | 1,0% |
| SmishX: bắt được / báo nhầm | 84,7% / 9,9% |

So sánh F2 trên validation (NB / **SVM** / CharCNN): tiếng Việt 79,6 / **92,1** / 84,8; tiếng Anh 91,8 / **93,8** / 92,6;
song ngữ 92,3 / **93,6** / 92,9.

### 5.2 Tầng 2 tiếng Việt (9 lớp)

| Model | CV macro-F1 (dùng để chọn) | Test macro-F1 | Tin thật đợt 3 | Cả chuỗi tầng 1 → 2 |
|---|---|---|---|---|
| Naive Bayes | 70,2 ± 4,5 | 72,5 | 6/9 | 5/9 |
| **SVM** | **79,5 ± 4,6** | **76,1** | 6/9 | 5/9 |
| CharCNN | 61,9 ± 8,1 | 58,2 | 5/9 | 4/9 |

### 5.3 Tầng 2 tiếng Anh (6 lớp)

| Model | CV macro-F1 | Gold macro-F1 / acc | SmishX macro-F1 / acc | Chuỗi tầng 1 → 2 (SmishX) |
|---|---|---|---|---|
| Naive Bayes | 75,8 ± 1,7 | 73,8 / 79,1 | 58,8 / 78,9 | 71,1 |
| **SVM** | **82,0 ± 1,2** | **83,7 / 87,3** | 56,3 / 72,5 | 64,1 |
| CharCNN | 78,0 ± 0,9 | 83,2 / 87,3 | 52,3 / 65,5 | 59,2 |

Những điểm cần giải thích khi viết:
- **SmishX 56,3 thấp một phần do cách tính:** lớp social chỉ có 1 tin nhưng vẫn chiếm 1/6 macro-F1. Bỏ lớp này ra thì SVM đạt 67,5.
  Phần còn lại do khác nguồn: 9 tin không phải tiếng Anh, 17 tin định dạng email-to-SMS, tin trúng thưởng kiểu Anh cũ.
- **NB tốt hơn SVM trên SmishX** nhưng vẫn giữ SVM, vì quy tắc chọn (CV) đã chốt trước. Ghi điểm này thành một hạn chế.
- **Nhãn IMC25 có nhiễu:** 27% tin rà tay không phải scam hoặc không dùng được. Nhãn loại đúng 90,9%, sau khi sửa bằng luật đúng 96,4%.
  Điểm trên tập nhãn nhiễu (80,0) thấp hơn trên gold (83,7).
- Lỗi tập trung ở **social_impersonation và other_scam**; các lớp giả mạo thương hiệu gần như không nhầm nhau.
- Có một nhãn vàng có thể sai (tin "Twitter: unusual Login attempt" mang nhãn gov, đúng ra là other_scam). Nhóm quyết định giữ nguyên, chỉ ghi chú.

### 5.4 Phát hiện chính từ phân tích lỗi
1. Tầng 1 **không bắt được lừa đảo giọng cá nhân** ("mượn tiền", "con cấp cứu", "sếp nhờ"): 0/20. Demo dùng luật để cảnh báo thay.
2. Lừa đảo **không có link** khó bắt hơn: có link 85,7%, yêu cầu chuyển vào STK 66,7%, yêu cầu gọi điện/nhắn Zalo 71,0%.
3. Mô hình có học "tên miền lạ = scam" nhưng **phân biệt được tên miền chính thống**. Bỏ link khỏi tin scam thì chỉ 11,4% tin hết bị báo scam,
   tức mô hình dựa vào cả nội dung.
4. **Margin < 0,3 thì mô hình đoán gần như may rủi** (đúng khoảng 50%). Demo hiện "mô hình phân vân" khi gặp trường hợp này.
5. Test tiếng Anh lạc quan hơn thực tế vì IMC25 test giống train hơn SmishX. Con số thực tế là SmishX.

### 5.5 Giới hạn cần nêu
- Nhãn tiếng Anh chỉ được rà một phần (711 tin nghi sai); AI có hỗ trợ rà nhãn.
- Một phần dữ liệu tiếng Việt (`vie-spam-sms`) chưa che thông tin cá nhân.
- Tin lừa đảo tiếng Việt thật còn ít, nên khoảng tin cậy rộng.
- Scam tiếng Việt để train chỉ từ một nguồn (tập Tuấn); loại scam tiếng Anh cũng chỉ từ một nguồn (IMC25).
- Gần như không bắt được lừa đảo qua Zalo/Messenger và giọng cá nhân.
- Danh sách lớp tầng 2 tiếng Anh khác tiếng Việt, vì do dữ liệu có sẵn quyết định.

### 5.6 Kết quả bổ sung 03/12
- **F2 tầng 1 phải tách theo tiếng.** Test gộp 91,9; tiếng Anh 93,0; tiếng Việt chỉ 69,9.
- **Nhãn tiếng Anh sai.** Rà 200 tin test ngẫu nhiên: đổi 41 nhãn (đều từ IMC25), bỏ 11 tin. Trên 189 tin còn lại, SVM:
  F2 95,1 → **87,2**, báo nhầm 6,9% → **41,3%**. Ba mô hình gần hòa (87,2 / 87,2 / 87,5). Mẫu này có nhiều tin dịch vụ dễ nhầm,
  nên 41,3% không phải tỉ lệ báo nhầm ngoài đời.
- **SVM không thắng nhờ ký tự.** Cùng chỉ xem từ, SVM hơn NB: tầng 1 93,6 / 92,3; tầng 2 Việt 78,3 / 70,2; tầng 2 Anh 80,6 / 75,8.
  Thêm ký tự chỉ cải thiện nhẹ.
- **SVM không thắng mọi nơi.** Test tiếng Việt tầng 1: CharCNN F2 78,7 so với SVM 69,9, nhưng báo nhầm 11,9% so với 3,3%.
  Tầng 2 Anh trên SmishX: NB 58,8 so với SVM 56,3.
- **Tin OTP tiếng Anh bị báo nhầm.** Trong train tiếng Anh, 32/35 tin có chữ OTP mang nhãn lừa đảo.
- Cách giải thích các độ đo và câu trả lời phản biện: [NHAT_KY_BUOI_GIANG.md](NHAT_KY_BUOI_GIANG.md).

---

## 6. Trạng thái và việc còn lại

| Phần | Trạng thái |
|---|---|
| Dữ liệu, tầng 1, tầng 2 VI, tầng 2 EN, nhận diện ngôn ngữ, `predict_pipeline` | ✅ Xong |
| Phân tích lỗi | ✅ Tầng 1 + tầng 2 VI (`PHAN_TICH_LOI.md`); tầng 2 EN có trong `reports/tier2_en/` |
| Gói demo (`demo_bundle.zip`) | ✅ Đóng gói lại 03/12, đủ 4 mô hình |
| Giao diện demo (Gradio) | ⬜ Có hướng dẫn và code mẫu: [HUONG_DAN_UI.md](HUONG_DAN_UI.md) |
| Báo cáo LaTeX (`report/`) | ⬜ Đã có sườn, đang viết (phân công ở mục 7) |
| Slide | ⬜ |

---

## 7. Phân công viết báo cáo

Sườn LaTeX nằm ở `report/`, mỗi chương một file trong `report/Contents/`. Tổng ước tính khoảng **46 trang nội dung**; mỗi người
khoảng **23 trang**. Cách chia dưới đây đi theo mạch nội dung, để mỗi người phụ trách trọn một khối và ít phải chờ nhau:
- **Thành:** khối **dữ liệu → hệ thống → kết quả tầng 2**. Đây là những phần gắn với các quyết định gán nhãn và xử lý dữ liệu.
- **Nam:** khối **bối cảnh → lý thuyết → độ đo → kết quả tầng 1 → tổng kết**.

### 7.1 Bảng phân công

| Chương / mục (file) | Nội dung chính | Trang (ước) | Người viết | Tài liệu nguồn |
|---|---|---|---|---|
| **Ch.1 Giới thiệu** (`GioiThieu.tex`) | Lý do, mục tiêu, phạm vi, cấu trúc báo cáo | 3 | **Nam** | README mục 1–2, `SUON_BAO_CAO.md` ch.1 |
| **Ch.2 Cơ sở lý thuyết** (`CoSoLyThuyet.tex`) | Định nghĩa ham/spam/scam, bài toán 2 tầng, NLP + TF-IDF, NB, SVM, CharCNN, công trình liên quan (≥ 3) | 10 | **Nam** | `definition_of_ham_spam_scam.md`, `SUON_BAO_CAO.md` ch.2, thư mục `DO_AN_TONG_HOP/PAPER/` (ngoài repo) |
| **3.1 Mô tả bộ dữ liệu** (`GiaiPhapHienThuc.tex`) | Các nguồn, gán nhãn lại và rà soát, crawl tin thật, gộp trùng + chia theo khuôn, lối tắt, che thông tin, phân bố | 8 | **Thành** | `NHAT_KY_THAY_DOI_DU_LIEU.md`, `HANDOFF_xu_ly_du_lieu_tieng_viet.md`, `TU_LIEU_CHE_THONG_TIN.md`, `HUONG_DAN_RA_TANG2_EN.md` |
| **3.2–3.3 Giải pháp + hiện thực** | Kiến trúc 2 tầng, nhận diện ngôn ngữ, tiền xử lý, đặc trưng, cài NB/SVM/CharCNN, quy tắc chọn model, source code | 5 | **Thành** | README mục 1, 5; `configs/*.yaml`; `src/scam_baseline/` |
| **3.4 Ghép hệ thống và demo** | `predict_pipeline`, đầu vào/đầu ra, ảnh giao diện | 2 | **Nam** | `demo/README.md`, `src/scam_baseline/predict.py` |
| **4.1 Các độ đo** (`KetQuaDanhGia.tex`) | Accuracy, P, R, F1, macro-F1, F2, CV chia theo khuôn, khoảng Wilson | 2 | **Nam** | `src/scam_baseline/evaluation.py`, `SUON_BAO_CAO.md` mục 2.8–2.9, mục 9 ở dưới |
| **4.2 Nhận diện ngôn ngữ + 4.3 Kết quả tầng 1** | Bảng 3 model × 3 thiết lập, tin thật, SmishX, rerank, lý do chọn SVM | 4 | **Nam** | `reports/langid/summary.md`, `reports/tier1/tier1_selection.md`, `rerank_experiment.md` |
| **4.4 Kết quả tầng 2 tiếng Việt** | CV, test, tin thật đợt 3, F1 từng lớp | 3 | **Thành** | `reports/tier2_vi/summary.md`, `NHAT_KY_TANG2.md` |
| **4.5 Kết quả tầng 2 tiếng Anh** | Gold, SmishX, noisy test, chất lượng nhãn IMC25 | 3 | **Thành** | `reports/tier2_en/summary.md`, `data/processed_tier2_en/build_summary.json` |
| **4.6 Chuỗi tầng 1 → 2 + 4.7 Phân tích lỗi + 4.8 Kết luận** | 8 phát hiện ở mục 5.4 | 3 | **Thành** | `PHAN_TICH_LOI.md`, `reports/error_analysis/summary.md` |
| **Ch.5 Tổng kết** (`TongKet.tex`) | Nhận xét, hạn chế, hướng phát triển | 2 | **Nam** | Mục 5.5 ở trên, `TONG_KET_TIEN_DO.md` mục 4 |
| Phần đầu: Tóm tắt, Lời cảm ơn | – | 1 | **Thành** | – |
| Tài liệu tham khảo (`Outro/`) | Mỗi người tự thêm `\bibitem` cho phần mình trích | – | Cả hai | – |
| **Tổng** | | **≈ 46** | **Thành ≈ 23 · Nam ≈ 23** | |

Nếu một người bận hơn, có thể chuyển mục 3.4 (demo, 2 trang) hoặc mục 4.2 (nhận diện ngôn ngữ, khoảng 1 trang) sang người kia
mà không làm đứt mạch nội dung.

### 7.2 Việc làm chung
- **Đọc chéo:** mỗi người đọc phần của người kia trước khi chốt, kiểm tra số liệu khớp với `reports/`.
- **Thống nhất thuật ngữ** (xem mục 9) và cách ghi số: dùng dấu phẩy thập phân (83,7), phần trăm ghi rõ trên tập nào.
- **Hình và bảng:** ma trận nhầm lẫn có sẵn ở `artifacts/<...>/confusion_matrix_*.png`; copy vào `report/Images/` rồi chèn.
- **Bảng phân công nhiệm vụ** ở trang đầu (`report/Intro/PhanCong.tex`): điền theo bảng 7.1 khi đã chốt.
- **Biên dịch:** `latexmk -pdf main.tex` trong thư mục `report/` (máy đã có MiKTeX), hoặc tải thư mục lên Overleaf.

### 7.3 Thứ tự nên viết
1. Nam viết **4.1 Độ đo** trước, vì các mục kết quả của cả hai người đều dùng đến.
2. Thành viết **3.1 Dữ liệu** trước, vì chương 1 (phạm vi dữ liệu) và chương 4 đều tham chiếu.
3. Hai người viết song song phần còn lại; **Ch.5 Tổng kết** viết cuối, sau khi đọc chéo xong chương 4.

---

## 8. Đọc tài liệu nào khi viết mục nào

| Cần gì | Đọc |
|---|---|
| Bức tranh chung, lệnh chạy | `README.md` |
| Tiến độ, quyết định từng ngày, giới hạn | `docs/TONG_KET_TIEN_DO.md` |
| Mọi thay đổi dữ liệu và lý do | `docs/NHAT_KY_THAY_DOI_DU_LIEU.md` |
| Kỹ thuật xử lý dữ liệu tiếng Việt | `docs/HANDOFF_xu_ly_du_lieu_tieng_viet.md` |
| Tầng 2 tiếng Việt: lớp, quyết định, tư liệu báo cáo | `docs/NHAT_KY_TANG2.md` (mục 7), `docs/GIAI_THICH_TANG2_VA_META_FEATURES.md` |
| Tầng 2 tiếng Anh: cách rà nhãn | `docs/HUONG_DAN_RA_TANG2_EN.md`, `data/review/en_tier2_review_v1.csv` |
| Phân tích lỗi | `docs/PHAN_TICH_LOI.md` |
| Vì sao che thông tin (câu trả lời khi bảo vệ) | `docs/TU_LIEU_CHE_THONG_TIN.md` |
| Thí nghiệm ghép model | `docs/rerank_experiment.md` |
| Sườn báo cáo chi tiết (gợi ý nội dung từng mục) | `docs/SUON_BAO_CAO.md` |
| Định nghĩa nhãn | `definition_of_ham_spam_scam.md` |
| Số liệu gốc | `reports/tier1/`, `reports/tier2_vi/`, `reports/tier2_en/`, `reports/error_analysis/`, `reports/langid/` |

---

## 9. Thuật ngữ dùng thống nhất trong báo cáo

| Thuật ngữ | Nghĩa |
|---|---|
| Tầng 1 / tầng 2 | Tầng 1 phân ham/spam/scam; tầng 2 phân loại hình lừa đảo |
| Khuôn tin (template family) | Nhóm tin gần giống nhau, chỉ khác số/link/tên. Chia tập theo khuôn để chống rò rỉ |
| Rò rỉ dữ liệu | Tin gần giống nhau nằm cả ở train lẫn test, làm điểm test cao giả |
| Lối tắt (shortcut) | Mô hình học một dấu hiệu sai, ví dụ "có dấu = scam" |
| External | Tập chấm từ nguồn khác, không dùng khi train hay chọn model (SmishX, tin crawl) |
| Gold test | 110 tin IMC25 do nhóm rà tay, dùng làm test chính của tầng 2 tiếng Anh |
| Noisy test | Phần test IMC25 còn lại, giữ nhãn gốc có nhiễu; chỉ để so sánh |
| F2 | Giống F1 nhưng coi recall quan trọng gấp đôi precision; dùng chọn model tầng 1 |
| Macro-F1 | Trung bình F1 các lớp, mỗi lớp trọng số bằng nhau; dùng chọn model tầng 2 |
| CV chia theo khuôn | Kiểm định chéo 5 lượt, các tin cùng khuôn luôn chung một phía train/test |
| Margin | Khoảng cách giữa điểm lớp cao nhất và lớp thứ hai của SVM; < 0,3 nghĩa là mô hình phân vân |
| Chuỗi tầng 1 → 2 | Tỉ lệ tin được tầng 1 báo scam **và** tầng 2 đoán đúng loại |
