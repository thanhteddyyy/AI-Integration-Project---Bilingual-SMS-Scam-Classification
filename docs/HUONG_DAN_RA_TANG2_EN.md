# Hướng dẫn rà nhãn tầng 2 tiếng Anh (30/11)

File rà: `data/review/en_tier2_review_v1.csv` (313 dòng, mở bằng Excel, mã hóa UTF-8).
Tạo lại bằng: `PYTHONPATH=src py -3.11 scripts/export_en_tier2_review.py` (seed 42, chạy lại ra đúng file này).
**Chú ý:** chạy lại sẽ ghi đè file, nên phải lưu file đã rà sang tên khác trước, ví dụ `en_tier2_review_v1_done.csv`.

## 1. Trong file có gì

| role | Nguồn | Số dòng | Dùng để |
|---|---|---|---|
| `gold_test` (EN2_001–150) | IMC25, phần **test**, mỗi khuôn 1 tin, ~25 tin/lớp theo nhãn IMC25 | 150 | Test vàng + đo tỉ lệ nhãn IMC25 sai |
| `external` (EN2_151–313) | **Toàn bộ** 163 tin scam SmishX | 163 | External tin thật |

Các tin đã sắp theo lớp gợi ý để rà liền một mạch.

## 2. Các cột

| Cột | Ý nghĩa |
|---|---|
| `imc_scam_type` | Nhãn gốc của IMC25, đã gộp government + telecom thành `gov_utility_services` (SmishX để trống) |
| `suggested_scam_type` | Nhãn gợi ý. IMC25: lấy nhãn IMC25 nếu luật không bắt được gì hoặc luật đồng ý; nếu luật ra lớp khác thì lấy theo luật |
| `suggest_rule` | Luật nào bắt được, kèm từ khóa trúng |
| `flag` | `CHECK: ...`: **ưu tiên xem kỹ**. IMC25: luật và nhãn IMC25 khác nhau (16 tin). SmishX: không luật nào bắt được, tạm gợi ý `other_scam` (21 tin) |
| **`review_label`** | Bạn điền. **Để trống = scam.** Điền `spam` / `legitimate` nếu tin không phải lừa đảo; điền `exclude` nếu không dùng được (không phải tiếng Anh, chỉ có link, bị cắt cụt) |
| **`review_scam_type`** | Bạn điền. **Để trống = đồng ý `suggested_scam_type`.** Chỉ điền khi muốn đổi lớp |
| `review_note` | Ghi chú tùy ý (nên ghi lý do khi đổi lớp) |

## 3. 6 lớp (bám định nghĩa tiếng Việt, mục 2.6 của `GIAI_THICH_TANG2_VA_META_FEATURES.md`)

Quy tắc chung giống tiếng Việt: **xếp theo thực thể bị mạo danh** trước, không xếp theo nơi nhận tiền.

| Lớp | Gồm |
|---|---|
| `banking_finance` | Ngân hàng, ví, ứng dụng thanh toán, sàn tiền ảo (TD, Wells Fargo, SBI, PayPal, Zelle, Paytm, Binance, MetaMask), thẻ tín dụng |
| `gov_utility_services` | Cơ quan nhà nước (IRS, HMRC, thuế, phí cầu đường, phạt, y tế, COVID) + dịch vụ thiết yếu (điện, nước, **nhà mạng / SIM**) |
| `delivery_logistics` | Bên giao hàng, bưu điện (USPS, DHL, UPS, An Post, "your parcel / package") |
| `prize_lottery` | Trúng thưởng, rút thăm, quà, khảo sát nhận quà |
| `social_impersonation` | Giả làm **cá nhân**: "Hi Mum, số mới", nhắn nhầm số, làm quen rồi dụ dỗ |
| `other_scam` | Phần còn lại: tài khoản thương hiệu không phải ngân hàng (Netflix, Amazon, Apple, Instagram), việc làm / đầu tư (tiếng Anh không có lớp riêng), hẹn hò, chợ online |

Các điểm cần bạn quyết khi rà (agent đang gợi ý như sau):
- **Netflix/Amazon "payment failed / billing"** → `other_scam`, vì thực thể bị mạo danh không phải ngân hàng.
- **Việc làm / đầu tư / crypto** (job offer, "join our BTC group") → `other_scam`, vì tiếng Anh không có lớp `job_task_scam` / `investment`.
- **Trúng thưởng do nhà mạng gửi** ("YOU HAVE WON! As a valued Vodafone customer") → `prize_lottery`, vì kịch bản chính là trúng thưởng.

## 4. Những gì agent thấy khi xem lướt (để bạn để ý)
- IMC25 có **khá nhiều tin không phải scam**: "Hi", "Your Wefast order is confirmed", "IndusInd UPI registration successful",
  tin cảnh báo thật của ngân hàng ("PBB: ALERT ON PHONE SCAM! DO NOT RESPOND..."), tin tuyên truyền chống tham nhũng.
  Tin nào như vậy thì điền `review_label` (`legitimate`/`spam`). Số tin này dùng để báo cáo tỉ lệ nhãn IMC25 sai.
- Lớp `other_scam` của IMC25 chứa nhiều tin thuộc lớp khác (trúng thưởng Tata Safari, phí cầu đường, tiền điện, "Hi mum").
- SmishX có tin **không phải tiếng Anh** (Pháp, Đan Mạch, Tây Ban Nha, Ý, Phần Lan, tiếng Trung bị lỗi mã) và tin chỉ có link
  (`<URL>`, `hello <URL> Reply STOP`). Gợi ý: điền `exclude` cho các tin này, vì model tiếng Anh không nên bị chấm trên chúng.
- SmishX có nhiều tin gần giống nhau (TD Access-Locked, U-S-P-S ID…): cứ rà từng tin; lúc chấm agent sẽ báo cả số theo khuôn.

## 5. Rà xong thì
Lưu thành `data/review/en_tier2_review_v1_done.csv` rồi báo agent. Agent sẽ làm bước 3: config + train tầng 2 tiếng Anh, chấm
trên 150 tin test vàng và trên SmishX.
