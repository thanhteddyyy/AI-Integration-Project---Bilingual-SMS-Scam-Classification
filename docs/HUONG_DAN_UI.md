# Hướng dẫn làm giao diện demo

Dành cho thành viên làm UI. Phần dự đoán đã xong. Bạn chỉ cần làm trang web gọi nó, không cần train gì.

## 1. Bạn cần làm ra gì?

Một trang Gradio, chạy trên laptop:

```text
┌──────────────────────────┬──────────────────────────────┐
│ Ô dán tin nhắn           │ LỪA ĐẢO (nền đỏ)             │
│ [Kiểm tra] [Xóa]         │ Loại: Mạo danh ngân hàng     │
│                          │ Từ khiến máy nghi: khoa, top │
│ Tin mẫu để bấm           │ Lời khuyên                   │
│                          │ Chi tiết: điểm, ngôn ngữ     │
└──────────────────────────┴──────────────────────────────┘
```

## 2. Cài đặt (khoảng 10 phút)

Cần Python 3.11 hoặc mới hơn và file `demo_bundle.zip` do nhóm gửi. Mô hình không có trên GitHub.

```powershell
# giải nén demo_bundle.zip, rồi:
cd demo_bundle
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python try_pipeline.py --text "Tai khoan bi khoa, xac thuc tai vcb-xacminh.top"
```

Thấy dòng "Tin lừa đảo" là cài đúng. Đừng đổi phiên bản `scikit-learn`, vì mô hình có thể không mở được.

## 3. Máy trả về gì?

```python
from scam_baseline.predict import ScamDetector
r = ScamDetector("models").predict("nội dung tin")
```

| Khóa | Nghĩa | Dùng để |
|---|---|---|
| `label` | `legitimate`, `spam`, `scam`; tin rỗng là `None` | Chọn màu |
| `label_vi` | Tên nhãn tiếng Việt | Tiêu đề |
| `label_margin` | Khoảng cách với nhãn thứ hai | Dưới 0,3: hiện "máy đang phân vân" |
| `tier1_top_words` | Danh sách (từ, điểm) | Từ khiến máy nghiêng về nhãn này |
| `scam_type_vi` | Loại lừa đảo, chỉ có khi `scam` | Dòng "Loại" |
| `scam_type_scores`, `scam_type_margin` | Điểm các loại | Dưới 0,3: hiện 2 loại cao nhất |
| `advice` | Lời khuyên | Khung lời khuyên |
| `warnings` | Cảnh báo chuyển tiền | **Luôn hiện, kể cả khi tin là bình thường** |
| `language` | `vi` hoặc `en` | Chi tiết |
| `label_scores` | Điểm từng nhãn | Chi tiết |

Điểm **không phải phần trăm**. Không ghi "95% lừa đảo".

## 4. Code mẫu chạy được

Lưu thành `app.py` trong thư mục `demo_bundle`:

```python
from html import escape

import gradio as gr
from scam_baseline.predict import SCAM_TYPE_VI, ScamDetector

detector = ScamDetector("models")
COLORS = {"scam": "#b3261e", "spam": "#8a5a00", "legitimate": "#1b6e3c"}
UNSURE = 0.3
EXAMPLES = [
    "Mai 8h họp nhóm ở thư viện nhé, nhớ mang laptop",
    "Flash sale! 50% off all shoes this weekend. Shop now at http://shoes.com. Reply STOP to opt out",
    "Vietcombank thong bao: Tai khoan cua quy khach bi tam khoa, vui long xac thuc tai vcb-xacminh.top",
    "Tuyen CTV lam viec tai nha, luong 500k-2tr/ngay, chi can dien thoai. Ket ban Zalo 0901234567",
    "USPS: your package is on hold due to an incomplete address. Update here: http://usps-redelivery.top",
    "Mẹ ơi con đang cấp cứu, chuyển giúp con 5 triệu vào STK 0123456789",
    "Your OTP is 482913. Do not share it with anyone.",
]


def box(title, text, color):
    return (f'<div style="border-left:6px solid {color};padding:10px 14px;margin:8px 0">'
            f"<b>{escape(title)}</b><br>{escape(text)}</div>")


def check(text):
    if not (text or "").strip():
        return box("Chưa có tin nhắn", "Hãy dán một tin vào ô bên trái.", "#666"), {}
    r = detector.predict(text)
    if r["label"] is None:
        return box("Không đọc được tin", "Tin không còn chữ sau khi làm sạch.", "#666"), {}

    color = COLORS[r["label"]]
    html = [f'<div style="background:{color};color:white;padding:16px;font-size:22px"><b>{escape(r["label_vi"])}</b></div>']
    if r["label_margin"] < UNSURE:
        html.append(box("Máy đang phân vân", "Hai nhãn có điểm gần nhau, nên kiểm tra lại.", "#8a5a00"))
    if r["scam_type"]:
        kind = r["scam_type_vi"]
        if r["scam_type_margin"] < UNSURE:
            two = sorted(r["scam_type_scores"], key=r["scam_type_scores"].get, reverse=True)[:2]
            kind = "Phân vân giữa: " + " / ".join(SCAM_TYPE_VI[t] for t in two)
        html.append(box("Loại lừa đảo", kind, color))
    if r["tier1_top_words"]:
        html.append(box("Từ khiến máy chọn nhãn này", ", ".join(w for w, _ in r["tier1_top_words"]), "#555"))
    if r["advice"]:
        html.append(box("Lời khuyên", r["advice"], "#1f5fa8"))
    for warning in r["warnings"]:
        html.append(box("Cảnh báo", warning, "#b3261e"))
    details = {"ngôn ngữ": r["language"], "điểm từng nhãn (không phải %)": r["label_scores"],
               "khoảng cách hai nhãn đầu": r["label_margin"], "điểm từng loại": r["scam_type_scores"]}
    return "".join(html), details


with gr.Blocks(title="Phát hiện tin nhắn lừa đảo") as demo:
    gr.Markdown("# Phát hiện tin nhắn lừa đảo Việt – Anh")
    gr.Markdown("Kết quả chỉ để tham khảo. Hãy kiểm tra qua kênh chính thức.")
    with gr.Row():
        with gr.Column():
            message = gr.Textbox(lines=6, label="Tin nhắn", placeholder="Dán tin nhắn vào đây")
            with gr.Row():
                button = gr.Button("Kiểm tra", variant="primary")
                clear = gr.Button("Xóa")
            gr.Examples(EXAMPLES, inputs=message, label="Tin mẫu")
        with gr.Column():
            result = gr.HTML()
            with gr.Accordion("Chi tiết", open=False):
                details = gr.JSON()
    button.click(check, message, [result, details], api_name="check")
    clear.click(lambda: ("", "", {}), outputs=[message, result, details])

if __name__ == "__main__":
    demo.launch()
```

Chạy: `.venv\Scripts\python app.py`, rồi mở địa chỉ hiện ra (thường là `http://127.0.0.1:7860`).

## 5. Kiểm tra trước khi nộp

| Tin | Phải thấy |
|---|---|
| "Mai 8h họp nhóm…" | Bình thường, màu xanh |
| "Flash sale! 50% off…" | Spam, màu vàng nâu |
| "Vietcombank thong bao…" | Lừa đảo, ngân hàng |
| "Tuyen CTV…" | Lừa đảo, việc làm |
| "USPS: your package…" | Lừa đảo, giao hàng |
| "Mẹ ơi con đang cấp cứu…" | Bình thường **kèm cảnh báo chuyển tiền** |
| "Your OTP is 482913…" | Lừa đảo, loại khác: **máy sai, giữ để nói về hạn chế** |
| Ô trống | Dòng nhắc, không lỗi |
| `<b>xin chao</b>` | Không vỡ trang |

## 6. Quy định

- **Không** sửa thư mục `scam_baseline` và `models`.
- **Không** thêm luật để một tin cụ thể ra kết quả đẹp.
- **Không** dùng `share=True` hay đưa lên mạng khi nhóm chưa đồng ý. Không dùng tin thật có thông tin cá nhân.
- Xong thì chép `app.py` vào `demo/app.py` trong repo. Đừng để bản duy nhất trong `demo_bundle`: lệnh đóng gói **xóa và tạo lại** thư mục đó.
- Quay sẵn một video demo để dự phòng.

## 7. Chia việc gợi ý

| Bước | Thời gian |
|---|---|
| Cài đặt, chạy được code mẫu | 30 phút |
| Chỉnh màu, bố cục, chữ | 1–2 giờ |
| Chạy bảng kiểm tra mục 5 | 30 phút |
| Quay video dự phòng | 30 phút |
