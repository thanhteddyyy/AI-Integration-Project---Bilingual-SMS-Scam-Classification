# Gói demo – phát hiện tin nhắn lừa đảo song ngữ (cho người làm demo Gradio)

Gói này chứa **3 model bắt buộc** (Tầng 1 song ngữ, nhận diện ngôn ngữ, Tầng 2 tiếng Việt) **+ 1 model tùy chọn** (Tầng 2 tiếng Anh – tự động đóng gói kèm nếu `artifacts/tier2_en/final/model.joblib` tồn tại) và code dự đoán. Không cần GPU, không cần PyTorch.
Tạo gói bằng `py -3.11 scripts/package_demo.py` → thư mục `demo_bundle/` + file `demo_bundle.zip`
(model không có trong git, nên phải gửi file zip này).

## 1. Cài đặt

```bash
cd demo_bundle
python -m venv .venv            # Python 3.11 khuyến nghị
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt # scikit-learn ĐÚNG phiên bản ghi trong file (model lưu bằng joblib)
python try_pipeline.py --text "Tai khoan cua quy khach bi khoa, xac thuc tai vcb-xacminh.top"
```

## 2. Dùng trong code

```python
from scam_baseline.predict import ScamDetector
detector = ScamDetector("models")        # nạp các model 1 lần (~10 giây), rồi ~0,15 giây/tin
r = detector.predict("Mẹ ơi con đang cấp cứu, chuyển giúp con 5 triệu vào STK 0123456789")
print(r["label_vi"], r["scam_type_vi"], r["advice"], r["warnings"])
```

## 3. Kết quả trả về (`dict`) – giao diện cố định

| Khóa | Kiểu | Ý nghĩa |
|---|---|---|
| `input` | str | Tin gốc |
| `language`, `language_confidence` | str, float | `vi` / `en` và xác suất của bộ nhận diện ngôn ngữ |
| `label` | str | `legitimate` / `spam` / `scam` (tầng 1) |
| `label_vi` | str | Tên tiếng Việt của nhãn, dùng để hiển thị |
| `label_scores` | dict | Điểm SVM từng lớp. **Không phải xác suất**: lớn hơn = khả năng cao hơn |
| `label_margin` | float | Chênh lệch giữa 2 điểm cao nhất. Nhỏ (< 0,3) = model phân vân |
| `tier1_top_words` | list[(từ, điểm)] | Từ/cụm từ trong tin đẩy model về nhãn đã chọn (để giải thích) |
| `scam_type`, `scam_type_vi` | str \| None | Loại lừa đảo (tầng 2) – có giá trị khi `label == "scam"` (9 loại với tiếng Việt; 6 loại với tiếng Anh nếu gói có `tier2_en`, ngược lại `None`) |
| `scam_group`, `scam_group_vi` | str \| None | Nhóm theo định nghĩa (`3.1 Giả mạo tổ chức`, `3.2 Lừa đảo tài chính & việc làm ảo`, `3.3 Trúng thưởng & quà giả`, `Mở rộng: giả danh cá nhân`, `Mở rộng: khác`) |
| `scam_type_scores`, `scam_type_margin` | dict, float \| None | Điểm SVM tầng 2 và độ chênh 2 lớp cao nhất |
| `tier2_top_words` | list | Từ đặc trưng của loại lừa đảo |
| `advice` | str \| None | Lời khuyên tiếng Việt theo loại lừa đảo |
| `warnings` | list[str] | Cảnh báo bằng luật, **không đổi nhãn**. Hiện có: tin yêu cầu chuyển/mượn tiền → nhắc gọi điện xác minh |
| `notes` | list[str] | Ghi chú, ví dụ `"Chưa có model tầng 2 tiếng Anh (artifacts/tier2_en/final/model.joblib)."` khi gói thiếu model EN |
| `tier1_text`, `tier2_text` | str | Văn bản thực sự đưa vào model (đã che số/chuẩn hóa placeholder), để debug |

- **9 loại lừa đảo tiếng Việt:** `banking_finance`, `gov_utility_services`, `delivery_logistics`, `job_task_scam`, `investment`, `loan_debt`, `prize_lottery`, `social_impersonation`, `other_scam`.
- **6 loại lừa đảo tiếng Anh:** `banking_finance`, `gov_utility_services`, `delivery_logistics`, `prize_lottery`, `social_impersonation`, `other_scam`.

## 4. Giao diện Gradio (`demo/app.py`)

Giao diện đầy đủ đã được dựng sẵn tại [`demo/app.py`](app.py), tự động tìm bộ model ở `--artifacts`, `demo/models/`, `demo/demo_bundle/models/`, `demo_bundle/models/` hoặc `artifacts/`. Nếu chưa có file `.joblib`, app tự động chuyển sang **chế độ xem trước (Mock)** để kiểm tra bố cục và định dạng đầu ra trước.

```bash
# Chạy bằng môi trường đã cài trong demo/demo_bundle/.venv
demo\demo_bundle\.venv\Scripts\python.exe demo\app.py

# Hoặc chỉ định thư mục model cụ thể / chế độ xem trước Mock
python demo/app.py --artifacts demo/demo_bundle/models
python demo/app.py --mock
```

Giao diện gồm:
- Ô nhập tin nhắn + **8 kịch bản mẫu** dự đoán chính xác ở cả 2 ngôn ngữ (tin bình thường VI, tin OTP ngân hàng hợp lệ VI, tin bình thường EN, spam quảng cáo EN, mạo danh ngân hàng VI, mạo danh công an/phạt nguội VI, tuyển CTV việc làm VI, mạo danh giao hàng EN).
- Thẻ kết quả phân loại theo màu sắc, `language`, `label_margin` (cảnh báo *"Mô hình phân vân"* khi `margin < 0,3`), loại lừa đảo tầng 2 (hiển thị 2 loại gần nhất nếu `scam_type_margin < 0,3`) + khuyến nghị, cảnh báo luật và bảng điểm `decision_function` + JSON kỹ thuật.

## 5. Lưu ý khi trình bày

- **Tầng 2:** tiếng Việt hỗ trợ **9 loại**; tiếng Anh hỗ trợ **6 loại** (tùy chọn theo `models/tier2_en/final/model.joblib` trong gói demo — nếu thiếu model này, tin tiếng Anh dừng ở `legitimate`/`spam`/`scam` và ghi chú trong `notes`).
- **Điểm không phải xác suất.** Nếu muốn hiển thị "độ tin cậy", hãy dùng `label_margin` (chênh lệch điểm) và ghi rõ.
- **Tin "mượn tiền" giống tin người quen** thường bị đoán là ham: lừa đảo nằm ở việc tài khoản người gửi bị chiếm, nội dung tin không phân biệt được. Demo hiển thị cảnh báo trong `warnings`. Đây là **giới hạn đã nêu** trong báo cáo, không phải lỗi.
- Tin tiếng Việt được tự động che số điện thoại, số tiền, ngày giờ (`[NUMBER]`, `[MONEY]`…); tin tiếng Anh được chuẩn hóa placeholder (`<URL>`, `<PHONE>`…) giống dữ liệu lúc train.
- Phiên bản model và số liệu đánh giá: xem `MODEL_INFO.md` trong gói.
