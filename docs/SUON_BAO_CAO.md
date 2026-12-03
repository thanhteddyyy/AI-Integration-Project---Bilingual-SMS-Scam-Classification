# Sườn báo cáo – Phát hiện tin nhắn lừa đảo song ngữ Việt–Anh

> **Cập nhật 03/12. Đọc phần này trước.** Sườn gốc soạn ngày 28/11, chia 7 chương. File LaTeX hiện có **5 chương**:
> chương 3 và 4 của sườn nằm trong `GiaiPhapHienThuc.tex`; chương 5 nằm trong `KetQuaDanhGia.tex`; chương 6 (demo) là mục 3.4; chương 7 là `TongKet.tex`.
>
> Chỗ nào khác nhau thì dùng `TONG_QUAN_DU_AN.md` mục 5. Khi viết, nhớ:
> - Có **tầng 2 tiếng Anh** (6 loại), bổ sung sau sườn gốc.
> - F2 tầng 1 phải **tách tiếng**: gộp 91,9; Anh 93,0; Việt 69,9.
> - Nhãn tiếng Anh chỉ rà một phần. AI có hỗ trợ rà nhãn. Không viết "toàn bộ dữ liệu được gán tay".
> - SVM đứng đầu **theo tiêu chí chọn**, không phải ở mọi phép đo.
> - Một phần dữ liệu Việt chưa che thông tin cá nhân.
> - Hình và bảng: xem cuối file.

Soạn 28/11/2026. Dựa trên: yêu cầu môn học (`[261] Plan-Student-Huy.docx.md`), báo cáo tham khảo cùng môn
(`THAM KHẢO/[studocu.com] … DATH 2352301, 2352286, 2313053.pdf` – 5 chương: Giới thiệu → Cơ sở lý thuyết → Giải pháp và hiện thực →
Kết quả và đánh giá → Tổng kết) và toàn bộ tài liệu trong `docs/`.

**Khác với báo cáo tham khảo:** đồ án này có phần dữ liệu lớn hơn nhiều (gộp 6 nguồn, gán nhãn lại, chống rò rỉ, crawl tin thật),
nên **tách dữ liệu thành một chương riêng** (chương 3) và thêm **chương Demo** (yêu cầu "mô tả đầu vào, đầu ra, chạy code demo").

**Cách đọc sườn:** mỗi mục ghi *nội dung cần viết*, 📊 *bảng/hình cần có*, 📁 *lấy tư liệu ở đâu*. Số liệu dùng bản chính thức
(Colab 28/11). Độ dài gợi ý tính theo trang A4.

---

## 0. Phần đầu

- **Trang bìa:** ĐHQG TP.HCM – Trường ĐH Bách khoa – Khoa KH&KT Máy tính; "BÁO CÁO ĐỒ ÁN TỔNG HỢP HƯỚNG TRÍ TUỆ NHÂN TẠO";
  đề tài: *"Phát hiện và phân loại tin nhắn lừa đảo song ngữ Việt–Anh"*; GVHD; SVTH (họ tên, MSSV); TP.HCM, tháng/năm.
- **Bảng phân công nhiệm vụ** (tên – nhiệm vụ – % tham gia). *Chưa điền.*
- **Danh sách hình vẽ, danh sách bảng, mục lục** (tự sinh).
- **Danh mục từ viết tắt:** SMS, OTP, NLP, TF-IDF, NB, SVM, CNN, CharCNN, F1/F2, MCC, CV, OCR, PII, LSH.

---

## Chương 1. Giới thiệu (≈ 2–3 trang)

### 1.1 Lý do chọn đề tài
- Lừa đảo qua tin nhắn (smishing) tăng mạnh trên thế giới và ở Việt Nam: dẫn số liệu thiệt hại từ phần mở đầu của các paper IMC25 và
  "7726 User Reports" (ví dụ: hơn 300 nghìn tin lừa đảo mỗi ngày; thiệt hại ở Mỹ, Anh, Úc), cộng tin cảnh báo của Công an / báo chí Việt Nam
  (lấy từ chính các bài đã crawl).
- Khó khăn riêng: tin nhắn ngắn, chỉ có nội dung và số gửi; kẻ gian đổi link, đổi cách viết (không dấu, "Vjettel"); **cùng nội dung có thể
  là quảng cáo hợp lệ, tin rác hay lừa đảo**.
- Khoảng trống: ít công trình cho **tiếng Việt**, gần như không có dữ liệu **song ngữ**; các bộ lọc thường chỉ có 2 nhãn (spam / không spam)
  nên không phân biệt quảng cáo phiền phức với lừa đảo nguy hiểm, và không cho biết **kiểu lừa đảo** để khuyên người dùng.
- → Lý do chọn đề tài + lý do chọn hướng phân loại có giám sát (khớp bảng chủ đề của môn: Naive Bayes, SVM, CNN).

### 1.2 Mục tiêu đề tài
- **Tổng quát:** xây dựng hệ thống nhận một tin nhắn Việt/Anh, cho biết ham / spam / scam; nếu là lừa đảo tiếng Việt thì cho biết loại
  và lời khuyên.
- **Cụ thể về kỹ thuật:**
  1. Xây dựng một bộ dữ liệu song ngữ thống nhất nhãn từ nhiều nguồn, chống rò rỉ giữa train và test.
  2. Hiện thực và so sánh **3 phương pháp**: Naive Bayes, Linear SVM, CharCNN (tự xây bằng PyTorch).
  3. Hệ thống **2 tầng**: tầng 1 (ham/spam/scam), tầng 2 (9 loại lừa đảo tiếng Việt).
  4. Đánh giá bằng các độ đo phù hợp dữ liệu lệch lớp (F2, macro-F1, MCC, khoảng tin cậy) và **trên tin nhắn thật** ngoài tập dữ liệu.
  5. Demo: nhập tin → kết quả + giải thích.

### 1.3 Phạm vi đề tài
- **Dữ liệu:** 6 nguồn (bảng ở chương 3); tiếng Việt và tiếng Anh; chỉ nội dung văn bản (không dùng số gửi, thời gian, ảnh).
- **Bài toán:** tầng 1 phân loại 3 lớp; tầng 2 phân loại 9 loại, **chỉ tiếng Việt**.
- **Công nghệ:** Python 3.11, scikit-learn (NB, SVM, TF-IDF), PyTorch (CharCNN), pandas; Google Colab (GPU T4) để train; Kaggle để crawl.
- **Ứng dụng:** prototype + giao diện demo (Gradio), chưa triển khai thành ứng dụng thật.
- **Ngoài phạm vi:** tầng 2 tiếng Anh; nhận diện người gửi (tài khoản bị chiếm); dùng LLM hoặc model train sẵn (môn học không cho phép).

### 1.4 Những việc nhóm đã thực hiện
Liệt kê ngắn (không gọi là "đóng góp mới" – môn học không yêu cầu): bộ dữ liệu song ngữ gán nhãn lại; phát hiện và sửa rò rỉ / lối tắt;
thu thập tin lừa đảo tiếng Việt thật từ báo chí; hệ thống 2 tầng; phân tích lỗi; demo.

### 1.5 Cấu trúc báo cáo
Một đoạn mô tả các chương.

---

## Chương 2. Cơ sở lý thuyết và công trình liên quan (≈ 8–10 trang)

### 2.1 Bài toán phân loại tin nhắn
- Phân loại văn bản có giám sát: đầu vào văn bản X, đầu ra nhãn y.
- **Định nghĩa ham / spam / scam** và các nhóm lừa đảo (3.1 giả mạo tổ chức, 3.2 tài chính & việc làm ảo, 3.3 trúng thưởng, 3.4 mã độc)
  theo `definition_of_ham_spam_scam.md`; căn cứ pháp lý: Nghị định 91/2020/NĐ-CP (tin quảng cáo hợp lệ phải có `[QC]` + cú pháp từ chối).
- Smishing là gì; khác phishing email ở điểm nào.
- Phân loại **phân cấp 2 tầng**: vì sao tách (tầng 1 cần dữ liệu song ngữ lớn; tầng 2 chỉ cần tin lừa đảo có nhãn loại).
- 📁 `definition_of_ham_spam_scam.md`, `docs/GIAI_THICH_TANG2_VA_META_FEATURES.md` mục 2.6.

### 2.2 Xử lý ngôn ngữ tự nhiên và tiền xử lý văn bản
- Thuật ngữ: corpus, document, token, vocabulary, n-gram.
- Chuẩn hóa: Unicode NFC, HTML entity, khoảng trắng; **vì sao không bỏ dấu câu, số, link** (là dấu hiệu lừa đảo) – khác báo cáo
  tham khảo (họ bỏ ký tự đặc biệt, stop word).
- Đặc thù tiếng Việt: có dấu / không dấu, teencode, viết tắt, cố tình viết sai ("M0BlF0NE").
- **Che thông tin (placeholder / pseudonymization):** `[MONEY]`, `[NUMBER]`, `[NAME]`.
- 📁 `docs/TU_LIEU_CHE_THONG_TIN.md` mục 1–3.

### 2.3 Biểu diễn đặc trưng
- Bag-of-words → TF-IDF (công thức tf, idf, sublinear tf, chuẩn hóa L2).
- n-gram từ (1–2) và **n-gram ký tự (3–5, `char_wb`)**: vì sao ký tự giúp với lỗi chính tả, biến thể, tên miền.
- Ví dụ minh họa một tin → vector (vài chiều).

### 2.4 Naive Bayes (Multinomial)
- Định lý Bayes, giả định độc lập, MAP, log-probability (tránh underflow), làm trơn Laplace/Lidstone (α).
- Ưu / nhược điểm; vì sao NB yếu khi phân bố từ giữa train và tin thật khác nhau.
- Công trình liên quan dùng NB cho lọc spam.

### 2.5 Support Vector Machine (Linear SVM)
- Siêu phẳng, lề (margin), hinge loss, tham số C; one-vs-rest cho nhiều lớp; `class_weight=balanced` cho dữ liệu lệch lớp.
- **Điểm quyết định (decision function) không phải xác suất** → đồ án dùng **chênh lệch giữa 2 điểm cao nhất (margin)** làm độ chắc chắn.
- Vì sao SVM tuyến tính hợp với văn bản nhiều chiều thưa (Joachims 1998).
- Ưu / nhược điểm.

### 2.6 Mạng tích chập mức ký tự (CharCNN)
- Kiến trúc theo Zhang, Zhao, LeCun (2015): embedding ký tự → Conv1d nhiều kích thước kernel → max pooling → dropout → lớp tuyến tính.
- Hàm mất mát cross-entropy có trọng số lớp; AdamW; dừng sớm; vì sao cần nhiều dữ liệu.
- 📊 Hình kiến trúc CharCNN của nhóm (kernel 3/4/5/7, 128 kênh).

### 2.7 Nhận diện ngôn ngữ
- Phân loại ngôn ngữ bằng n-gram ký tự + Naive Bayes; khó khăn với tin rất ngắn và tiếng Việt không dấu.

### 2.8 Độ đo đánh giá
- Ma trận nhầm lẫn; Accuracy; Precision; Recall; F1; **Fβ – F2** (recall quan trọng gấp đôi precision: bỏ sót lừa đảo nguy hiểm hơn báo nhầm);
  **macro-F1** (mọi lớp như nhau); MCC; tỉ lệ báo nhầm (FPR).
- **Khoảng tin cậy Wilson 95%** cho tỉ lệ trên mẫu nhỏ.
- Vì sao **không dùng Accuracy** để chọn mô hình (dữ liệu lệch lớp).

### 2.9 Phương pháp đánh giá đúng
- Chia train / validation / test; **rò rỉ dữ liệu** (data leakage) khi tin gần trùng nằm ở cả train và test.
- **Chia theo nhóm (group split)** và **CV theo nhóm** (`StratifiedGroupKFold`).
- **Tập external** (dữ liệu ngoài đời) để đo khả năng tổng quát.
- **Học lối tắt (shortcut learning)** – Geirhos và cộng sự (2020).

### 2.10 Công trình liên quan (yêu cầu môn học: ≥ 3)
Mỗi công trình: bài toán – dữ liệu – phương pháp – kết quả chính – **nhóm học / dùng gì từ công trình**. Gợi ý (đều có PDF trong `PAPER/`):

| # | Công trình | Nhóm dùng gì |
|---|---|---|
| 1 | Agarwal, Papasavva, Suarez-Tangil, Vasek (2025). *Fishing for Smishing: Understanding SMS Phishing Infrastructure and Strategies by Mining Public User Reports.* IMC '25. DOI 10.1145/3730567.3764431 | Bộ dữ liệu IMC25 (tập chính tiếng Anh); cách phân loại 7 kiểu lừa đảo |
| 2 | Agarwal, Suarez-Tangil, Vasek (2025). *An Overview of 7726 User Reports: Uncovering SMS Scams and Scammer Strategies.* arXiv 2508.05276 | Phân biệt spam với scam; phân loại 12 kiểu lừa đảo → cơ sở chọn 9 lớp tầng 2 |
| 3 | Salman, Ikram, Kaafar (2022). *An Empirical Analysis of SMS Scam Detection Systems.* arXiv 2210.10451 | So sánh ML truyền thống với học sâu; vấn đề dữ liệu cũ, lệch lớp, thiếu benchmark |
| 4 | Zhang, Zhao, LeCun (2015). *Character-level Convolutional Networks for Text Classification.* arXiv 1509.01626 | Kiến trúc CharCNN nhóm tự cài lại |
| 5 | Wang và cộng sự (2025). *Can You Walk Me Through It? Explainable SMS-Phishing Detection Using LLM-Based Agents.* SOUPS 2025 | Bộ SmishX (external tiếng Anh); hướng dùng LLM (đối chiếu: môn học không cho dùng) |
| 6 | Jiang (2024). *Detecting Scams Using Large Language Models.* arXiv 2402.03147 | Hướng LLM – nêu ở phần so sánh / hướng phát triển |
| 7 | Wei & Zou (2019). *EDA: Easy Data Augmentation Techniques…* arXiv 1901.11196; Feng và cộng sự (2021). *A Survey of Data Augmentation Approaches for NLP.* arXiv 2105.03075 | Augment có kiểm soát cho lớp thiểu số tiếng Việt |
| 8 | Gomaa & Fahmy (2013). *A Survey of Text Similarity Approaches.* IJCA 68(13) | Jaccard / n-gram để gom tin gần trùng |
| 9 | Lenzerini (2002). *Data Integration: A Theoretical Perspective.* PODS | Lý thuyết gộp dữ liệu nhiều nguồn |
| 10 | Tập SpamScam (Tuấn), vie-spam-sms, SMS Phishing Dataset (Mishra & Soni) | Nguồn dữ liệu – *cần bổ sung trích dẫn gốc chính xác* |

- 📊 Bảng tổng hợp như trên (rút gọn) ở cuối mục.

---

## Chương 3. Dữ liệu (≈ 6–8 trang)

### 3.1 Tổng quan các nguồn dữ liệu
- 📊 Bảng: nguồn – ngôn ngữ – số dòng gốc – nhãn gốc – **vai trò** (tập chính / bổ sung / chỉ chấm).
- Vì sao phải gộp nhiều nguồn: không nguồn nào đủ một mình (tập Tuấn chỉ có tin scam do một tác giả soạn theo mẫu và báo nhầm tin thật
  24% nếu train một mình; IMC25 chỉ có khoảng 200 tin bình thường).
- 📁 `README.md` mục 4, `docs/NHAT_KY_THAY_DOI_DU_LIEU.md`.

### 3.2 Chuẩn gán nhãn
- Cây quyết định ham / spam / scam (định nghĩa) + quy tắc bổ sung của nhóm (X1–X4+: ví dụ link tên miền lạ = scam; cờ bạc + tên miền
  cờ bạc = scam).
- Thứ tự ưu tiên gán `scam_type` (5 quy tắc, "đơn vị bị mạo danh trước").
- 📁 `definition_of_ham_spam_scam.md`, `docs/HANDOFF_xu_ly_du_lieu_tieng_viet.md` (bảng X1–X4+), `docs/NHAT_KY_TANG2.md` mục 2.

### 3.3 Làm sạch và gán nhãn lại
- Tiếng Việt: nhãn gốc tập Tuấn chỉ có 0/1, tách scam/spam bằng từ khóa bị sai nhiều → rà tay toàn bộ (bản v3: 2.065 ham / 285 spam / 641 scam).
- Tiếng Anh: rà 711 tin nghi sai, 524 tin đổi nhãn hoặc loại; thống nhất ký hiệu che giữa các nguồn.
- Tin trùng nhưng nhãn mâu thuẫn → loại và ghi lại.
- 📊 Bảng số tin trước/sau.

### 3.4 Gộp trùng và chia tập theo khuôn (chống rò rỉ)
- Trùng y hệt → gần trùng (SimHash + Union-Find) → **khuôn tin** (Jaccard cụm 3 từ ≥ 0,5).
- Chia train/val/test **theo khuôn**; giữ nguyên test của tập Tuấn để so với bài gốc ("cách B": bỏ 199 tin train cùng khuôn với test).
- Kết quả: trước khi sửa **80%** tin scam test có tin cùng khuôn trong train → sau khi sửa **0**.
- 📊 Hình minh họa 3 tin cùng khuôn; bảng trước/sau.

### 3.5 Các lối tắt đã phát hiện và xử lý
- "Có dấu = scam" → thêm tin cá nhân thật (`vie_sms` dev): báo nhầm tin thật **24% → 0,1%**.
- "Số chữ số" đo cách che của từng nguồn chứ không đo lừa đảo → không dùng meta-features.
- Che số không đồng đều giữa các nguồn → che số đầu vào ở bước dự đoán (mục 3.6).
- 📁 `docs/NHAT_KY_THAY_DOI_DU_LIEU.md`, `docs/TU_LIEU_CHE_THONG_TIN.md` mục 6, `docs/NHAT_KY_TANG2.md` mục 7.4.

### 3.6 Che thông tin
- Che gì, giữ gì (giữ link); 3 lý do + căn cứ (Lison 2021, Geirhos 2020, nghiên cứu ẩn danh văn bản y tế); số liệu tự đo (che / không che).
- 📁 `docs/TU_LIEU_CHE_THONG_TIN.md` (có đoạn văn mẫu ở mục 5).

### 3.7 Cân bằng dữ liệu
- Giữ toàn bộ dữ liệu thật + `class_weight=balanced`; tiếng Anh giới hạn lớp scam 4.000 tin (phân tầng theo loại); augment có kiểm soát chỉ cho
  train tiếng Việt (bỏ dấu, thay từ đồng nghĩa, thay tên thực thể, teencode; 737 tin) – không đụng val/test/external.

### 3.8 Thu thập tin lừa đảo tiếng Việt thật (crawl báo chí)
- Quy trình: crawler đọc bài báo cảnh báo lừa đảo → lấy câu trích và ảnh chụp tin nhắn → EasyOCR → **người duyệt 100%** (gõ lại theo ảnh, gán nhãn,
  loại ảnh minh họa do AI vẽ, loại trùng) → che thông tin.
- 3 đợt: đợt 1–2 (44 tin scam + 4 ham sau duyệt); đợt 3 (44 ứng viên → giữ 10 → 9 dòng sau gộp khuôn; 6 tin trùng y hệt đợt cũ vì bài mới đăng lại ảnh cũ).
- Không dùng dữ liệu do LLM sinh.
- 📊 Bảng đợt – số ứng viên – giữ – lý do loại. 📊 Hình một ảnh chụp tin nhắn gốc (đã che).
- 📁 `docs/huong_dan_crawl_vi_scam.md`, `data/review/vi_crawl_run*_reviewed.csv`, `docs/PHAN_TICH_LOI.md` mục 7.

### 3.9 Dữ liệu tầng 2
- 565 tin lừa đảo khác nhau của tập Tuấn (409 khuôn) + 43 tin crawl đợt 1–2 vào train; chia 70/15/15 theo khuôn, lớp nào cũng có ở cả 3 tập.
- 9 lớp và lý do chọn (vì sao tách `loan_debt`, gộp nhà mạng vào `gov_utility_services`, giữ `social_impersonation`, không có lớp mã độc).
- 📊 Bảng phân bố 9 lớp (train/val/test, số khuôn). 📁 `reports/tier2_vi/summary.md` mục 1, `docs/GIAI_THICH_TANG2_VA_META_FEATURES.md` mục 2.6.

### 3.10 Thống kê bộ dữ liệu cuối cùng
- 📊 Bảng quy mô (tiếng Việt / tiếng Anh / song ngữ / tầng 2 × train / val / test / external). 📊 Biểu đồ phân bố nhãn theo nguồn.
- Bộ dữ liệu nộp kèm: `data/raw/` (gốc), `data/review/` (quyết định gán nhãn), `data/processed_bilingual/` và `data/processed_tier2_vi/` (dùng để train).

---

## Chương 4. Giải pháp và hiện thực (≈ 6–8 trang)

### 4.1 Kiến trúc tổng thể
- 📊 **Hình sơ đồ pipeline** (tin nhắn → làm sạch/che số → nhận diện ngôn ngữ → tầng 1 → tầng 2 → kết quả + cảnh báo). Lấy từ `README.md` mục 1.
- 📊 Hình quy trình huấn luyện (dữ liệu → xử lý → 3 mô hình → chọn theo quy tắc → đánh giá trên test và tin thật).

### 4.2 Tiền xử lý trong pipeline
- `clean_text`; che số tiếng Việt (`mask_vi`, giống hệt crawler, có test kiểm tra); ký hiệu tiếng Anh `<URL>`, `<PHONE>`…
- Quyết định che số đầu vào được đo bằng số liệu (bảng che / không che).

### 4.3 Hiện thực Naive Bayes
- TF-IDF từ 1–2, `min_df=2`, `max_df=0,995`, `sublinear_tf`, `fit_prior=false`.
  Tầng 1 song ngữ: α = 0,1, tối đa 150.000 đặc trưng. Tầng 2: α = 0,5, tối đa 60.000 đặc trưng. 📊 Bảng siêu tham số.

### 4.4 Hiện thực Linear SVM
- `FeatureUnion`: TF-IDF từ (1–2) + TF-IDF ký tự `char_wb` (3–5), `min_df=2`, `sublinear_tf`; `LinearSVC(C=1, class_weight=balanced)`.
- Số đặc trưng tối đa (từ / ký tự): tầng 1 song ngữ 150.000 / 200.000; tầng 2 60.000 / 100.000.
- Tầng 2 dùng **đúng siêu tham số của tầng 1 tiếng Việt** (`configs/vietnamese_3class.yaml`), không chỉnh riêng → tránh chỉnh tham số theo nhiễu
  trên tập validation nhỏ. 📁 `configs/bilingual.yaml`, `configs/tier2_vietnamese.yaml`.

### 4.5 Hiện thực CharCNN (PyTorch, tự xây)
- Bộ ký tự học từ train; embedding 64; Conv1d kernel 3/4/5/7 × 128 kênh; max pooling; dropout 0,35; cross-entropy có trọng số lớp;
  AdamW (lr 0,001, weight decay 1e-4); độ dài tối đa 256 ký tự. Kiến trúc giống nhau ở 2 tầng; khác ở huấn luyện: tầng 1 batch 64,
  tối đa 30 epoch, patience 5; tầng 2 (ít dữ liệu) batch 32, tối đa 60 epoch, patience 8.
- Vòng train tự viết: **5 epoch khởi động** không xét dừng sớm, dừng sớm theo **F2 lớp scam** (tầng 1) / macro-F1 (tầng 2) trên validation;
  lỗi đã gặp và sửa (lần đầu chọn nhầm epoch 1; config ghi `lr` thay vì `learning_rate`).
- 📊 Hình đường học (F2 validation theo epoch) – `notebooks/colab_tier1_tier2.ipynb` bước 6 hoặc `artifacts/*/charcnn/training_history.json`.

### 4.6 Nhận diện ngôn ngữ
- NB trên TF-IDF ký tự 1–3; bỏ ký hiệu che, link, số trước khi học (tránh học "có `[NUMBER]` = tiếng Việt"); thêm bản bỏ dấu của tin tiếng Việt.
- Kết quả: test 99,5%; tiếng Việt bỏ dấu 97,5%. 📁 `docs/NHAT_KY_TANG2.md` mục 8.1.

### 4.7 Quy tắc chọn mô hình
- Tầng 1: F2 lớp scam trên validation. Tầng 2: macro-F1 trung bình CV 5 lượt theo khuôn (vì validation chỉ khoảng 85 tin cho 9 lớp – một lần chia
  dao động 64–84). Quy tắc **cố định trước khi xem kết quả**; test và tin thật chỉ để báo cáo.

### 4.8 Ghép hệ thống – `predict_pipeline`
- Đầu vào: một chuỗi. Đầu ra: `dict` cố định (nhãn, điểm, margin, từ đặc trưng, loại lừa đảo, nhóm, lời khuyên, cảnh báo, ghi chú).
- Giải thích kết quả: từ có đóng góp dương lớn nhất (TF-IDF × trọng số SVM).
- Cảnh báo bằng luật cho yêu cầu chuyển / mượn tiền (không đổi nhãn) – vì sao.
- 📊 Bảng các khóa đầu ra. 📁 `demo/README.md` mục 3.

### 4.9 Áp dụng kiến thức KTLT và Cấu trúc dữ liệu & giải thuật
*(yêu cầu môn học – nên viết thành mục riêng, có độ phức tạp)*
- **Union-Find** (gộp nhóm tin trùng, nén đường đi) – `src/scam_baseline/data/dedup.py`, `family.py`.
- **SimHash 64-bit + chia băng (LSH)** tìm tin gần trùng: tránh so sánh O(n²) cặp, chỉ so trong cùng "xô" – `dedup.py`.
- **Jaccard trên tập cụm 3 từ** để gom khuôn tin.
- Băm ổn định (`stable_hash`) cho ID mẫu; biểu thức chính quy cho che thông tin.
- `StratifiedGroupKFold`; thiết kế theo cấu hình (YAML) để thêm dataset / ngôn ngữ không sửa code; 39 test tự động.

### 4.10 Môi trường, công cụ và cấu trúc mã nguồn
- Python 3.11, scikit-learn 1.9.1, PyTorch, pandas; Colab GPU T4; Kaggle (crawl).
- 📊 Cây thư mục rút gọn (`README.md` mục 5); link repo; cách chạy lại (`README.md` mục 7).

---

## Chương 5. Kết quả và đánh giá (≈ 8–10 trang)

### 5.1 Thiết lập thực nghiệm
- 3 thiết lập tầng 1 (tiếng Việt, tiếng Anh, song ngữ) × 3 mô hình; tầng 2 × 3 mô hình; các tập đánh giá; bản chính thức = lần chạy Colab 28/11.

### 5.2 Kết quả tầng 1
- 📊 Bảng val F2 scam 3 × 3 (NB / SVM / CharCNN): Việt 79,6 / **92,1** / 84,8; Anh 91,8 / **93,8** / 92,6; song ngữ 92,3 / **93,6** / 92,9.
- 📊 Bảng test: Precision / Recall / F2 lớp scam, MCC; bảng tách theo ngôn ngữ của model song ngữ.
- 📊 Ma trận nhầm lẫn (SVM song ngữ, test) – `artifacts/bilingual/svm/confusion_matrix_test.png`.
- Chọn **SVM song ngữ**: lý do (cao nhất validation; một model cho 2 ngôn ngữ; nhanh, không cần GPU khi chạy).
- 📁 `reports/tier1/tier1_selection.md`, `reports/bilingual/model_comparison.csv`.

### 5.3 Tầng 1 trên tin nhắn thật
- Tiếng Việt (crawl 3 đợt): SMS **35/39 (90%)**; Zalo/Messenger 2/14; báo nhầm tin thật `vie_sms` 1,0%.
- Tiếng Anh (SmishX): bắt được 84,7%, báo nhầm 9,9%.
- **So sánh 3 mô hình trên tin thật:** CharCNN ngang SVM trên test nhưng kém rõ trên tin thật (SMS khuôn mới 13/22 so với 19/22; báo nhầm 3,2%
  so với 1,0%; đợt 3: khuôn mới 2/7 so với 5/7) → "test tốt chưa chắc ngoài đời tốt".
- 📊 Bảng tỉ lệ bắt được theo nhóm (SMS khuôn mới / khuôn đã biết / chat) kèm khoảng tin cậy. 📁 `reports/vi_crawl_full/`, `reports/vi_crawl_run3/`.

### 5.4 Kết quả tầng 2
- 📊 Bảng CV macro-F1: SVM **79,5 ± 4,6**, NB 70,2 ± 4,5, CharCNN 61,9 ± 8,1; test macro-F1 76,1 / 72,5 / 58,2.
- 📊 Bảng F1 và recall từng lớp trên test (kèm khoảng tin cậy Wilson); kết quả ở mức nhóm định nghĩa.
- 📊 Ma trận nhầm lẫn 9 lớp – `artifacts/tier2_vi/svm/confusion_matrix_test.png`.
- Vì sao chọn theo CV chứ không theo validation một lần (validation 85,4 nhưng test 62,9 ở một lần chia; 10 cách chia cho test 64–84).
- 📁 `reports/tier2_vi/summary.md`, `docs/NHAT_KY_TANG2.md` mục 4.

### 5.5 Cả chuỗi tầng 1 → tầng 2 trên tin thật đợt 3
- Tầng 2 đúng **6/9**; cả chuỗi **5/9**; bảng từng tin (tầng 1 dự đoán gì, tầng 2 dự đoán gì). Nói rõ: mẫu nhỏ, chỉ để minh họa.
- 📁 `docs/PHAN_TICH_LOI.md` mục 7.

### 5.6 Các thí nghiệm phụ
- **Ghép SVM + CharCNN (rerank)** ở tầng 1: không hơn SVM đơn – `docs/rerank_experiment.md` (dùng model CharCNN của lần chạy Kaggle 26/11).
- **Giấu từng khuôn lớp `social_impersonation`** (A2): SVM nhận ra 8/10 khuôn, 19/23 tin chưa từng thấy.
- **Che tên ngân hàng nhận tiền** (A3): không có tác dụng rõ → không dùng.
- **Che / không che số đầu vào:** báo nhầm không đổi (1,03%), nhận ra spam 76,2% → 57,5%; tin vay tiền để số thật bị đoán ham.
- 📁 `docs/NHAT_KY_TANG2.md` mục 5, `docs/TU_LIEU_CHE_THONG_TIN.md` mục 4.

### 5.7 Phân tích lỗi
Dùng bảng tóm tắt 9 phát hiện ở đầu `docs/PHAN_TICH_LOI.md`. Các ý chính:
1. Lừa đảo giọng cá nhân: tầng 1 bắt **0/20** (nội dung giống tin người quen; lừa đảo nằm ở danh tính người gửi).
2. Lừa đảo không có link khó bắt hơn (có link 86%, yêu cầu chuyển khoản 67%).
3. Lối tắt "link lạ = scam" **không nguy hiểm**: thêm link lạ vào tin ham → 30% thành scam, link chính thống → 3%; bỏ link khỏi tin scam → 89% vẫn bị phát hiện.
4. SmishX báo nhầm do tin giao dịch thật có "Click link" (lệch miền dữ liệu), không do token link.
5. Test tiếng Anh lạc quan vì IMC25 test giống train hơn SmishX (độ giống trung bình 0,52 so với 0,36).
6. Margin < 0,3 → chỉ đúng khoảng 50% → dùng làm tín hiệu "mô hình phân vân" trong demo.
7. Tầng 2: lỗi tập trung ở ca ranh giới của quy tắc gán nhãn (8/12 lỗi "tự tin" là "hồ sơ vay … nộp phí vào TK + tên ngân hàng").
- 📊 Bảng phép thử phản thực tế (mục 3.1 của tài liệu phân tích lỗi). 📊 Bảng margin – độ chính xác. 📁 `reports/error_analysis/summary.md`.

### 5.8 Tính tái lập
- Chạy lại trên Colab: NB và SVM trùng từng con số; model SVM cho dự đoán trùng 100% trên 7.311 tin (tầng 1) và 608 tin (tầng 2);
  chỉ CharCNN lệch nhẹ do GPU. → Kết quả kiểm chứng được.

### 5.9 So sánh tham khảo với công trình liên quan
- Đặt kết quả của paper IMC25 cạnh kết quả nhóm trên phần IMC25, **ghi rõ không so trực tiếp được**: khác dữ liệu train (song ngữ, nhiều nguồn),
  nhãn (đã rà lại), cách chia (theo khuôn), độ đo. *Bạn đã nhận phần này – cần đọc paper để lấy số.*

### 5.10 Thảo luận
- Vì sao SVM thắng CharCNN với dữ liệu cỡ vài nghìn tin; vai trò n-gram ký tự; vì sao test cao hơn tin thật; giá trị của tập external.

---

## Chương 6. Demo (≈ 2–3 trang)

### 6.1 Mô tả đầu vào và đầu ra
- Đầu vào: chuỗi tin nhắn (Việt/Anh, có dấu hoặc không dấu). Đầu ra: bảng khóa của `predict_pipeline` (rút gọn từ `demo/README.md`).

### 6.2 Giao diện
- 📊 Ảnh chụp giao diện Gradio: ô nhập, nhãn + loại lừa đảo, từ đặc trưng, lời khuyên, cảnh báo, báo "mô hình phân vân" khi margin < 0,3.

### 6.3 Ví dụ chạy
- 📊 Bảng 7 tin mẫu (bước 10 của notebook Colab): Vietcombank giả, CSGT giả, vay tiền, tin tiếng Anh, tin bình thường, quảng cáo `[QC]` hợp lệ,
  "cho mượn tạm" (có cảnh báo).
- Một ca mô hình sai và cách hệ thống xử lý (cảnh báo bằng luật).

### 6.4 Cách cài đặt và chạy demo
- `demo_bundle.zip`, `pip install -r requirements.txt` (scikit-learn 1.9.1), lệnh chạy. Tốc độ: khoảng 10 giây nạp model, 0,15 giây/tin trên CPU.

---

## Chương 7. Tổng kết (≈ 2 trang)

### 7.1 Kết quả đạt được so với mục tiêu
- 📊 Bảng mục tiêu (mục 1.2) – kết quả – trạng thái.

### 7.2 Giới hạn
1. Lừa đảo qua chat và giọng cá nhân gần như không bắt được.
2. Scam tiếng Việt để train chỉ đến từ một nguồn (tập Tuấn), nhiều tin sinh theo mẫu.
3. Tin lừa đảo tiếng Việt thật còn ít → khoảng tin cậy rộng.
4. Tầng 2 chỉ tiếng Việt; lớp nhỏ (`social_impersonation` 20 tin) dao động mạnh.
5. Che số không đồng đều giữa các nguồn (đã đo, đã xử lý ở bước dự đoán).
6. Ca ranh giới của quy tắc gán `scam_type` (tên ngân hàng nhận tiền).
7. Nhãn IMC25 còn tin sai; test tiếng Anh lạc quan hơn thực tế.
- 📁 `docs/TONG_KET_TIEN_DO.md` mục 4, `docs/NHAT_KY_TANG2.md` mục 7.5.

### 7.3 Hướng phát triển
- Tầng 2 tiếng Anh (rà nhãn loại của IMC25).
- Dữ liệu chat (Zalo/Messenger) và thông tin người gửi để bắt lừa đảo giọng cá nhân.
- Che số đồng bộ cho mọi nguồn rồi train lại; sửa quy tắc 1 (chỉ tính ngân hàng bị mạo danh).
- Thu thập thêm tin lừa đảo không có link.
- Mô hình ngôn ngữ tiền huấn luyện cho tiếng Việt (nếu môn học cho phép) để so sánh.

---

## Tài liệu tham khảo

*Kiểm tra lại tác giả, năm, nơi đăng trước khi nộp. Các mục có ⚠️ chưa đối chiếu với bản gốc.*

1. S. Agarwal, A. Papasavva, G. Suarez-Tangil, M. Vasek. *Fishing for Smishing: Understanding SMS Phishing Infrastructure and Strategies
   by Mining Public User Reports.* IMC '25, 2025. DOI 10.1145/3730567.3764431.
2. S. Agarwal, G. Suarez-Tangil, M. Vasek. *An Overview of 7726 User Reports: Uncovering SMS Scams and Scammer Strategies.* arXiv 2508.05276, 2025.
3. M. Salman, M. Ikram, M. A. Kaafar. *An Empirical Analysis of SMS Scam Detection Systems.* arXiv 2210.10451, 2022.
4. X. Zhang, J. Zhao, Y. LeCun. *Character-level Convolutional Networks for Text Classification.* NeurIPS 2015 (arXiv 1509.01626).
5. Y. Wang và cộng sự. *Can You Walk Me Through It? Explainable SMS-Phishing Detection Using LLM-Based Agents.* SOUPS 2025.
6. L. Jiang. *Detecting Scams Using Large Language Models.* arXiv 2402.03147, 2024.
7. J. Wei, K. Zou. *EDA: Easy Data Augmentation Techniques for Boosting Performance on Text Classification Tasks.* EMNLP-IJCNLP 2019 (arXiv 1901.11196). ⚠️ nơi đăng
8. S. Y. Feng và cộng sự. *A Survey of Data Augmentation Approaches for NLP.* Findings of ACL 2021 (arXiv 2105.03075). ⚠️ nơi đăng
9. W. H. Gomaa, A. A. Fahmy. *A Survey of Text Similarity Approaches.* International Journal of Computer Applications 68(13), 2013.
10. M. Lenzerini. *Data Integration: A Theoretical Perspective.* PODS 2002.
11. R. Geirhos và cộng sự. *Shortcut learning in deep neural networks.* Nature Machine Intelligence 2(11), 665–673, 2020.
12. P. Lison và cộng sự. *Anonymisation Models for Text Data: State of the art, Challenges and Future Directions.* ACL-IJCNLP 2021.
13. C. Cortes, V. Vapnik. *Support-vector networks.* Machine Learning 20(3), 273–297, 1995.
14. T. Joachims. *Text categorization with Support Vector Machines: Learning with many relevant features.* ECML 1998.
15. A. McCallum, K. Nigam. *A Comparison of Event Models for Naive Bayes Text Classification.* AAAI-98 Workshop, 1998. ⚠️
16. Các nghiên cứu ẩn danh văn bản y tế: Vakili & Dalianis (BioNLP 2022); Baumgartner và cộng sự (2022) – `docs/TU_LIEU_CHE_THONG_TIN.md` mục 8.
17. Nghị định 91/2020/NĐ-CP về chống tin nhắn rác, thư điện tử rác, cuộc gọi rác.
18. Các bộ dữ liệu: SpamScam (Tuấn), vie-spam-sms-filtering, SMS Phishing Dataset for Machine Learning and Pattern Recognition (Mishra & Soni) – ⚠️ cần bổ sung trích dẫn gốc.
19. Thư viện: scikit-learn (Pedregosa và cộng sự, JMLR 2011), PyTorch (Paszke và cộng sự, NeurIPS 2019).

---

## Phụ lục (gợi ý)

- **A.** Bảng định nghĩa ham / spam / scam và ví dụ (rút gọn `definition_of_ham_spam_scam.md`).
- **B.** Bảng quy tắc gán nhãn bổ sung (X1–X4+) và thứ tự ưu tiên `scam_type`.
- **C.** Siêu tham số đầy đủ của từng mô hình (`configs/*.yaml`).
- **D.** Ví dụ tin nhắn mỗi lớp / mỗi loại lừa đảo (đã che thông tin).
- **E.** Hướng dẫn chạy lại (rút gọn `README.md` mục 6–7) và link notebook Colab.
- **F.** Câu hỏi thường gặp khi bảo vệ (lấy từ `docs/NHAT_KY_TANG2.md` mục 7.1 và `docs/TU_LIEU_CHE_THONG_TIN.md` mục 7).

---

## Danh sách hình và bảng cần chuẩn bị (cập nhật 03/12)

### Có ba loại hình

| Loại | Cách làm |
|---|---|
| **Biểu đồ** | Vẽ từ số liệu có sẵn, không train lại |
| **Sơ đồ** | Vẽ bằng draw.io |
| **Ảnh chụp** | Chụp giao diện demo |

Lưu mọi hình vào `report/Images/`. Số chương dưới đây theo file LaTeX trong `report/Contents/`.

### Hình bắt buộc

| Tên file | Chương | Vẽ gì | Lấy số ở đâu | Người đọc cần hiểu |
|---|---|---|---|---|
| `quy_trinh_du_lieu.png` | 3.1 | Sơ đồ: 6 nguồn → sửa nhãn → chia theo khuôn → train, validation, test | `NHAT_KY_THAY_DOI_DU_LIEU.md` | Dữ liệu được xử lý từng bước |
| `phan_bo_du_lieu.png` | 3.1 | Cột: số tin theo nhãn và nguồn | `data/processed_bilingual/modeling_data.csv` | Các nhãn lệch nhau |
| `truoc_sau_du_lieu.png` | 3.1 | Cột, 2 cặp: trùng khuôn 80% → 0; báo nhầm 24% → 0,1% | `NHAT_KY_THAY_DOI_DU_LIEU.md` mục 1 | Việc sửa dữ liệu có tác dụng |
| `so_do_hai_tang.png` | 3.2 | Sơ đồ: làm sạch → ngôn ngữ → tầng 1 → tầng 2 Việt hoặc Anh | `TONG_QUAN_DU_AN.md` mục 2 | Tin đi qua những bước nào |
| `svm_cong_diem.png` | 3.3 | Thanh cộng trừ: từ +0,49; ký tự +0,99; khởi đầu −0,79; tổng +0,69 | Hộp số liệu bên dưới | SVM quyết định thế nào |
| `giao_dien_demo.png` | 3.4 | Ảnh chụp giao diện | Thành viên làm UI | Sản phẩm trông ra sao |
| `so_sanh_mo_hinh.png` | 4.3–4.5 | Ba biểu đồ riêng: tầng 1, tầng 2 Việt, tầng 2 Anh; mỗi biểu đồ 3 mô hình | `reports/tier1`, `tier2_vi`, `tier2_en` | SVM đứng đầu theo tiêu chí chọn |
| `nham_lan_tang1_vi.png`, `nham_lan_tang1_en.png` | 4.3 | Hai bảng nhầm lẫn SVM, tách Việt và Anh | `artifacts/bilingual/svm/predictions_test.csv` | Tiếng Việt yếu hơn |
| `nham_lan_tang2_vi.png` | 4.4 | Bảng nhầm lẫn 9 loại | Có sẵn: `artifacts/tier2_vi/svm/confusion_matrix_test.png` | Nhầm loại nào với loại nào |
| `nham_lan_tang2_en.png` | 4.5 | Bảng nhầm lẫn 6 loại, 110 tin rà tay | Có sẵn: `artifacts/tier2_en/svm/confusion_matrix_test.png` | Như trên |
| `ra_200_tin.png` | 4.7 | Cột, 2 cặp: F2 95,1 → 87,2; báo nhầm 6,9% → 41,3% | `reports/tier1/en_test200_review.csv` | Điểm tiếng Anh cũ lạc quan |
| `bat_theo_loai_tin.png` | 4.7 | Thanh ngang: link 54/63; gọi điện hoặc Zalo 22/31; chuyển khoản 16/24; giọng người quen 0/20 | `reports/error_analysis/` | Máy yếu với tin nào |

**Số cho `svm_cong_diem.png`** (tin Vietcombank giả, tầng 1):

| Lớp | Từ | Ký tự | Khởi đầu | Tổng |
|---|---|---|---|---|
| Lừa đảo | +0,49 | +0,99 | −0,79 | **+0,69** |
| Thường | −0,24 | −0,75 | +0,53 | **−0,46** |
| Rác | −0,38 | −0,41 | −0,79 | **−1,58** |

### Phải ghi dưới hình

| Hình | Ghi chú bắt buộc |
|---|---|
| `truoc_sau_du_lieu` | 24% → 0,1% là SVM bản tiếng Việt trên `vie_sms`. Bản song ngữ là 1,0% |
| `so_sanh_mo_hinh` | Tầng 1 là F2 trên validation; tầng 2 là macro-F1 qua 5 lượt. Không so hai loại điểm. Tầng 2 cần vạch ± |
| `nham_lan_tang2_vi` | Giả người quen chỉ có 3 tin, cùng một khuôn |
| `ra_200_tin` | SVM, 189 tin dùng được. AI đề xuất nhãn, một thành viên xem lại và đồng ý. 41,3% không phải báo nhầm ngoài đời |
| `bat_theo_loai_tin` | Ba nhóm đầu là tin giọng tổ chức. Giọng người quen là nhóm riêng: 10 tin Tuấn và 10 tin crawl |

### Hình nên có, nếu còn chỗ

| Hình | Chương | Nguồn |
|---|---|---|
| Cây quyết định thường / rác / lừa đảo | 2.1 | `definition_of_ham_spam_scam.md` mục 4 |
| Con đường và lề của SVM | 2.4 | Vẽ minh họa |
| Kiến trúc CharCNN | 2.5 | `src/scam_baseline/models/charcnn.py` |
| Quá trình học của CharCNN | 3.3 | `artifacts/bilingual/charcnn/training_history.json` |
| F1 từng loại ở tầng 2 | 4.4, 4.5 | `reports/tier2_vi/per_class.csv`, `reports/tier2_en/per_class.csv` |
| Thử SVM chỉ từ, chỉ ký tự, cả hai | 4.3 | `reports/ablation/svm_word_char.csv` |
| Margin và tỉ lệ đoán đúng | 4.7 | `reports/error_analysis/t1_margin.csv` |

### Bảng cần có

| Bảng | Nguồn |
|---|---|
| Nguồn dữ liệu, số tin, phân bố các loại | `TONG_QUAN_DU_AN.md` mục 4, `reports/tier2_vi/summary.md`, `reports/tier2_en/summary.md` |
| Kết quả tầng 1, **tách Việt và Anh** | `reports/tier1/tier1_comparison.csv`, `TONG_QUAN_DU_AN.md` mục 5.6 |
| Kết quả tầng 2 và cả chuỗi | `reports/tier2_vi/summary.md`, `reports/tier2_en/summary.md` |
| Tin thật: SMS và Zalo/Messenger | `reports/vi_crawl_full`, `reports/vi_crawl_run3` |
| Phân tích lỗi | `PHAN_TICH_LOI.md` |
| Công trình liên quan | Mục 2.10 của file này |

### Không đưa vào báo cáo

- Tin nhắn thật có tên, số điện thoại, số tài khoản.
- Ảnh báo chí chưa rõ quyền sử dụng.
- Đám mây từ, vì khó rút ra kết luận.
- Bảng nhầm lẫn của cả 3 mô hình: để SVM trong bài, còn lại vào phụ lục.
- Số từ `artifacts/naive_bayes`, `artifacts/vietnamese_3class` trong bảng chính, và thư mục `final`. Mô hình `final` đã học cả tin chấm.

Cả báo cáo nên có khoảng 12–15 hình. Slide chỉ cần 6–8 hình.

### Trước khi nộp, kiểm tra

- [ ] Hình nào cũng có số, tên, và một câu nói người đọc cần thấy gì.
- [ ] Hình nào cũng ghi rõ tập dữ liệu và số tin.
- [ ] Trục tung bắt đầu từ 0, hoặc ghi rõ nếu không.
- [ ] Số trong hình khớp với bảng và với bài viết.
- [ ] Đọc được khi in đen trắng.

Cách chèn vào LaTeX:

```latex
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.85\textwidth]{Images/ra_200_tin.png}
  \caption{Điểm của SVM trước và sau khi rà nhãn (189 tin tiếng Anh).}
  \label{fig:ra-200-tin}
\end{figure}
```

---

## Đối chiếu với yêu cầu môn học

| Yêu cầu (`Plan-Student`) | Đáp ứng ở |
|---|---|
| Lý do chọn đề tài, mục tiêu, phạm vi | Chương 1 |
| Khảo sát kiến thức nền, ≥ 3 công trình liên quan | Chương 2 (mục 2.10 có 9 công trình) |
| Tự xây model trên framework (PyTorch) | Mục 2.6, 4.5 (CharCNN) |
| Train trên dataset cụ thể | Chương 3 (bộ dữ liệu cuối cùng, nộp kèm) |
| Không dùng API / model build sẵn | Mục 1.3 (ngoài phạm vi), 3.8 (không dùng dữ liệu LLM) |
| Áp dụng KTLT, DSA | Mục 4.9 |
| Reproduce paper / học một project AI | Mục 2.10 (IMC25, CharCNN), 4.5, 5.9 |
| Hiện thực 2–3 phương pháp, đánh giá bằng metric, giải thích kết quả | Chương 4, 5 |
| Mô tả đầu vào / đầu ra, chạy code demo | Chương 6 |
| Slide, Demo (source code + dataset), Report | Báo cáo này + repo + demo |
