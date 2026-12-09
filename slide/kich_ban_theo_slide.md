# Kịch Bản Thuyết Trình Theo Từng Slide (`slide/main.tex`)

> **Thời lượng gợi ý:** 8–10 phút trình bày + chạy demo trực tiếp ở Slide 8.  
> **Mạch trình bày:** *Vấn đề thực tế $\to$ Xử lý dữ liệu & chống rò rỉ $\to$ Đối chiếu 3 mô hình & chọn Linear SVM $\to$ Demo web Gradio.*

---

## Slide 1 — Trang bìa
* **Nội dung nói (~15 giây):**
  > *"Em chào thầy Trần Huy, nhóm em gồm Hoàng Phạm Tiến Thành và Từ Phương Nam xin phép trình bày Đồ án Tổng hợp hướng Trí tuệ nhân tạo với đề tài: **Phân loại tin nhắn SMS lừa đảo song ngữ Việt – Anh**."*

---

## Slide 2 — Tổng quan nội dung trình bày
* **Nội dung nói (~20 giây):**
  > *"Bài trình bày gồm 4 phần chính: (1) Lý do chọn đề tài và mục tiêu kiến trúc 2 tầng; (2) Tổng hợp 6 bộ dữ liệu cùng quá trình tiền xử lý, chống rò rỉ theo họ khuôn tin; (3) Đối chiếu thực nghiệm 3 mô hình tự huấn luyện từ đầu là Naive Bayes, Linear SVM và CharCNN để chốt Linear SVM cho cả hai tầng; và (4) Chạy Demo trực tiếp trên giao diện web Gradio."*

---

## Slide 3 — Lý do chọn đề tài và mục tiêu hệ thống
* **Nội dung nói (~1 phút):**
  > *"Lừa đảo qua SMS (Smishing) tại Việt Nam và quốc tế ngày càng phức tạp với các kịch bản giả mạo ngân hàng, cơ quan công an/phạt nguội, giao hàng hay tuyển cộng tác viên. Tin nhắn SMS rất ngắn, nhiều viết tắt, cố ý viết sai để né bộ lọc (`Vjettel`, `Techcom6ank`), và ở Việt Nam trộn lẫn cả có dấu, không dấu lẫn tiếng Anh.*
  > *Trong khi đó, đa số hệ thống cũ chỉ phân loại nhị phân `ham/spam`, chưa tách riêng nhóm `scam` nguy hiểm và chưa chỉ rõ thủ đoạn lừa đảo cụ thể. Nhóm thiết kế hệ thống **2 tầng song ngữ**, tự cài đặt và huấn luyện 100% từ đầu (không gọi API, không dùng BERT/LLM có sẵn hay dữ liệu do AI sinh): Tầng 1 phân loại `legitimate / spam / scam`, sau đó qua bộ nhận diện ngôn ngữ để định tuyến sang Tầng 2 phân loại 9 loại lừa đảo tiếng Việt hoặc 6 loại tiếng Anh."*

---

## Slide 4 — Các bộ dữ liệu sử dụng (6 nguồn độc lập)
* **Nội dung nói (~1 phút):**
  > *"Vì không có một bộ dữ liệu đơn lẻ nào đủ cho bài toán song ngữ 3 lớp và 2 tầng, nhóm tích hợp **6 nguồn độc lập**: tiếng Việt gồm tập SpamScam (bản v3), tập tin thật `vie-spam-sms` chia đôi 50/50 giữa phần phát triển và phần giữ lại làm external, cùng 3 đợt tin lừa đảo thật do nhóm tự crawl từ báo chí bằng EasyOCR và duyệt tay 100%; tiếng Anh gồm IMC25 (đã rà thêm 110 tin Gold test), SMS Phishing bổ sung tin hợp lệ, và SmishX khóa hoàn toàn làm external test.*
  > *Trong quá trình kiểm toán, nhóm chủ động loại bỏ hoàn toàn tập `social_spam_post` (vì thực chất là bản dịch máy từ tập UCI tiếng Anh gây rò rỉ chéo ngôn ngữ) và từ chối dùng VNPhish vì là dữ liệu do LLM sinh."*

---

## Slide 5 — Quá trình tiền xử lý và kiểm soát rò rỉ dữ liệu
* **Nội dung nói (~1,5 phút):**
  > *"Đây là phần đóng góp kỹ thuật cốt lõi giúp kết quả đánh giá phản ánh đúng thực tế:*
  > 1. **Chuẩn hóa nhãn:** Rà tay toàn bộ nhãn tiếng Việt (bản v3, đưa số scam tập Tuấn từ 272 lên 641) và 711 tin tiếng Anh nghi sai theo cây quyết định trong `definition_of_ham_spam_scam.md`; gán `scam_type` theo nguyên tắc **đơn vị bị mạo danh trước**.
  > 2. **Triệt tiêu rò rỉ theo khuôn tin:** Kiểm toán phát hiện 80% tin scam trong tập test gốc có bản cùng khuôn trong train. Nhóm dùng SimHash 64-bit kết hợp Jaccard 3-gram từ ($\ge 0,5$) và Union-Find để gom họ khuôn tin, loại bỏ 199 dòng trùng khuôn khỏi train — đưa rò rỉ từ **80% về 0%**.
  > 3. **Diệt lối tắt "có dấu = scam":** Trước đây do tập train thiếu tin cá nhân thật nên SVM báo nhầm **24,3%** tin thật tiếng Việt là scam. Khi bổ sung phần `dev` của `vie-spam-sms` vào train, tỷ lệ báo nhầm giảm xuống chỉ còn **0,1%** (mô hình Việt) và **1,0%** (mô hình song ngữ). Với tiếng Anh, quy đồng 5 thẻ giữ chỗ để tránh học lối tắt theo nguồn.
  > 4. **Che PII nhưng giữ URL:** Che số tiền, SĐT, STK thành `[MONEY]`, `[NUMBER]` đồng bộ giữa lúc train và suy luận, nhưng **giữ nguyên đường link** để bắt tên miền lạ.
  > 5. **Cân bằng lớp:** Giữ toàn bộ dữ liệu thật kết hợp `class_weight="balanced"`, giới hạn lớp scam tiếng Anh xuống 4.000 mẫu phân tầng, và chỉ augment có kiểm soát +737 tin tiếng Việt trong tập train."*

---

## Slide 6 — Các mô hình thử nghiệm và tiêu chí lựa chọn
* **Nội dung nói (~1 phút):**
  > *"Ở cả Tầng 1 và Tầng 2, nhóm đối chiếu công bằng 3 trường phái: (1) **Multinomial Naive Bayes** trên Word TF-IDF 1–2 (`fit_prior=False`); (2) **Linear SVM** tối ưu lề cực đại trên `FeatureUnion` ghép Word TF-IDF (1–2) và Char-wb TF-IDF (3–5); (3) **CharCNN** tự xây dựng bằng PyTorch với 4 nhánh `Conv1d` kích thước 3, 4, 5, 7.*
  > *Trước khi xem kết quả test, nhóm cố định quy tắc chọn: **Tầng 1 chọn theo $F_2$ lớp `scam` trên Validation** (coi trọng độ phủ gấp đôi độ chuẩn xác vì bỏ sót lừa đảo nguy hiểm hơn báo nhầm); **Tầng 2 chọn theo Macro-$F_1$ trung bình 5-fold CV chia theo khuôn tin** để các lớp ít mẫu cũng được đánh giá công bằng. Ở giữa hai tầng là bộ nhận diện ngôn ngữ Naive Bayes đạt **99,50%** trên test (và **97,52%** khi bỏ dấu tiếng Việt)."*

---

## Slide 7 — Kết quả thực nghiệm và quyết định chốt Linear SVM
* **Nội dung nói (~1,5 phút):**
  > *"Bảng bên trái là kết quả Tầng 1 chính thức chạy trên Google Colab (28/11): **Linear SVM** đứng đầu tiêu chí Validation $F_2$ ở cả 3 thiết lập (Việt 92,1%, Anh 93,8%, Song ngữ **93,65%**). Quan trọng hơn, trên tập tin thật ngoài đời, SVM song ngữ bắt được **19/22 (86,4%)** tin SMS lừa đảo khuôn mới (tổng cả 3 đợt SMS đạt **35/39 = 90%**) với tỷ lệ báo nhầm chỉ **1,0%**, vượt xa Naive Bayes (13,6%) và CharCNN (59,1%, báo nhầm gấp 3 lần).*
  > *Ở Tầng 2 bên phải, Linear SVM cũng dẫn đầu CV 5 lượt ở cả tiếng Việt 9 lớp (**79,5 ± 4,6%**, Test 76,1%) và tiếng Anh 6 lớp (**82,0 ± 1,2%**, Gold test 83,7%).*
  > *Nhóm cũng thử nghiệm bổ sung **meta-features** (nhưng bị học lối tắt đếm chữ số theo nguồn) và thử ghép **rerank SVM + CharCNN** (nhưng làm Val $F_2$ giảm từ 93,65% xuống 92,1% và tin thật tụt từ 19/22 xuống 15/22). Vì vậy nhóm chốt **Linear SVM đơn** cho toàn hệ thống: tổng quát tốt nhất, tất định 100%, đóng gói 4 model chỉ nặng ~18,4 MB và suy luận CPU khoảng 0,15 giây/tin."*

---

## Slide 8 — DEMO
* **Lệnh chạy Web Demo trước khi thuyết trình:**
  ```powershell
  & "C:\Users\USER\AppData\Local\Programs\Python\Python311\python.exe" demo\app.py
  ```
  Mở sẵn trình duyệt tại `http://127.0.0.1:7860`.

* **Kịch bản thao tác trên Demo:**
  1. Bấm nhanh một số trong **8 kịch bản mẫu có sẵn** trên giao diện (tin bình thường VI, tin OTP ngân hàng VI hợp lệ, tin bình thường EN, spam quảng cáo EN, mạo danh ngân hàng VI, mạo danh công an/phạt nguội VI, tuyển CTV việc làm VI, giao hàng EN) để cho thấy hệ thống phân loại đúng cả 2 ngôn ngữ, giải thích từ khóa và đưa khuyến nghị tầng 2.
  2. **Chủ động gõ tay 2 ca giới hạn để trình bày chiều sâu với giảng viên:**
     - **Ca 1 (Lừa đảo giọng người thân):** `"Mẹ ơi con đang cấp cứu, chuyển giúp con 5 triệu vào STK 0123456789"`  
       $\to$ Giải thích: Mô hình văn bản đoán `legitimate` vì câu chữ giống hệt tin người thân thật (hệ thống cố ý không ép học từ khóa gia đình để tránh báo nhầm tin thường), nhưng lớp luật an toàn `TRANSFER_REQUEST_RE` lập tức bật **Cảnh báo đỏ** nhắc gọi điện xác minh trước khi chuyển tiền.
     - **Ca 2 (OTP tiếng Anh ngắn thiếu tên thương hiệu):** `"Your OTP is 482913. Do not share it with anyone."`  
       $\to$ Giải thích: Ca này máy nhận nhầm thành `scam` (`other_scam`) vì trong tập train IMC25 tiếng Anh, 32/35 tin chứa chữ `OTP` / `do not share` mang nhãn lừa đảo (nhiễu từ số nhận OTP công cộng), ngược lại với tiếng Việt (162 tin OTP là `legitimate`) nên tin OTP tiếng Việt đoán đúng hoàn toàn.

---

## Câu hỏi phản biện thường gặp & Gợi ý trả lời
1. **Vì sao không dùng Deep Learning (CharCNN) hay BERT/LLM?**
   - Theo quy định đồ án, không dùng API hay model tiền huấn luyện sẵn; nhóm đã tự cài CharCNN bằng PyTorch để đối chiếu công bằng. Với SMS ngắn và cỡ mẫu vừa, CharCNN kém bền vững hơn ngoài miền (bắt 13/22 so với 19/22 của SVM, báo nhầm cao gấp 3 và dao động giữa các lần chạy GPU), trong khi Linear SVM + Word/Char TF-IDF ổn định, tất định 100% và chạy rất nhẹ trên CPU.
2. **Vì sao Tầng 1 dùng $F_2$ còn Tầng 2 dùng Macro-$F_1$?**
   - Tầng 1 là cửa ngõ sàng lọc: bỏ sót tin lừa đảo (rớt vào `ham`) gây mất tiền trực tiếp và Tầng 2 không cứu lại được, nên ưu tiên Recall gấp đôi Precision qua $F_2$. Tầng 2 phân loại 9/6 loại thủ đoạn, cần công bằng cho cả các lớp ít mẫu (như giao hàng, giả người quen), nên dùng trung bình cộng Macro-$F_1$ qua 5-fold CV theo khuôn tin.
3. **Làm sao biết model không học vẹt "có link = scam"?**
   - Nhóm đã chạy phép thử phản thực tế (`scripts/error_analysis.py`): thêm tên miền lạ (`.xyz`, `.top`) vào tin `ham` khiến 29,9% chuyển thành scam, còn thêm tên miền chính thống chỉ khiến 3,2% đổi nhãn; ngược lại bỏ link khỏi tin scam tiếng Việt thì gần 89% vẫn bị bắt nhờ nội dung chữ.
