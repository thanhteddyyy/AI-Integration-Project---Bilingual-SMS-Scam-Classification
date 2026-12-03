# Nhật ký: kịch bản giảng lại cho thành viên (03/12/2026)

Buổi giảng khoảng 40 phút. Cần một tờ giấy và máy chạy thử. Số liệu mô hình lấy từ lần chạy Colab 28/11 và 30/11.

```powershell
$env:PYTHONPATH="src"; py -3.11 scripts/try_pipeline.py
```

Gói `demo_bundle.zip` đã đóng lại ngày 03/12, có đủ 4 mô hình. Không dùng gói cũ ngày 27/11.

## Phần 1. Mở đầu bằng chạy thử (3 phút)

1. Gõ: `Vietcombank thong bao: Tai khoan cua quy khach bi tam khoa, vui long xac thuc tai vcb-xacminh.top`
   Máy trả lời: lừa đảo, loại ngân hàng. Đúng.
2. Gõ: `Your OTP is 482913. Do not share it with anyone.`
   Máy trả lời: lừa đảo. Sai.
3. Nói: "Vì sao máy đúng tin đầu mà sai tin sau? Hôm nay mình giải thích chuyện đó."

## Phần 2. Dữ liệu (8 phút)

- Tiếng Việt: Tuấn, vie-spam-sms, crawl báo. Tiếng Anh: IMC25, SMS Phishing, SmishX (chỉ để chấm).
- **Nhãn sai:** rà lại theo định nghĩa. Tập Tuấn: 272 thành 641 tin lừa đảo. Tiếng Việt rà gần hết, tiếng Anh chỉ rà 711 tin nghi sai.
- **Trùng khuôn:** giống đề thi là bài tập về nhà đổi số. 80% tin lừa đảo trong test trùng khuôn với train, sau khi chia lại còn 0.
- **Học mẹo:** train thiếu tin cá nhân nên máy tưởng "có dấu là lừa đảo". Báo nhầm 24%, nay 0,1% (bản Việt) và 1,0% (bản song ngữ).
- Hỏi: vì sao phải chia theo khuôn?

## Phần 3. SVM (10 phút)

- TF-IDF cắt và cân chữ, không biết nhãn. SVM nhìn nhãn để học trọng số.
- Ví dụ (số minh họa): `khóa` 2 × (+1) = +2; `link` 1 × (+0,5) = +0,5; tổng +2,5, là lừa đảo.
- Cho bạn ấy tính "Link họp đây nhé": +0,5 + 1,5 × (−1) = −1, là tin thường.
- Trọng số **không phải** số lần xuất hiện: `vietcombank` có trong 14 tin lừa đảo và 9 tin thường, nhưng trọng số lừa đảo là −0,37.
- Nhìn bằng hình: tìm con đường rộng giữa các nhóm, cho vài tin lấn đường nhưng bị phạt.
- Tầng 1: một SVM cho cả hai tiếng, không biết ngôn ngữ. Tầng 2: SVM Việt và SVM Anh riêng.

## Phần 4. Độ đo và vì sao chọn SVM (12 phút)

### 4.1 Hai câu hỏi gốc

- **Precision:** máy báo lừa đảo thì đúng bao nhiêu?
- **Recall:** lừa đảo thật thì bắt được bao nhiêu?

Ví dụ thật: SVM song ngữ, test tiếng Việt, có 104 tin lừa đảo.

| | Số tin |
|---|---|
| Bắt đúng | 70 |
| Bỏ sót | 34 |
| Báo nhầm | 15 |

- Precision = 70 / (70 + 15) = **82,4%**
- Recall = 70 / (70 + 34) = **67,3%**

### 4.2 F1 và F2

Cả hai gộp Precision (P) và Recall (R) thành một số.

- **F1 = 2PR / (P + R)**: coi hai bên quan trọng như nhau. Ở trên: **74,1**.
- **F2 = 5PR / (4P + R)**: nghiêng về Recall. Ở trên: **69,9**.

F2 thấp hơn F1 vì Recall là bên yếu hơn.

| Mô hình giả định | P | R | F1 | F2 |
|---|---|---|---|---|
| A: ít báo, hay bỏ sót | 90 | 50 | 64,3 | 54,9 |
| B: bắt nhiều, hay báo nhầm | 50 | 90 | 64,3 | 77,6 |

F1 coi A và B bằng nhau. F2 chọn B. Tầng 1 sợ bỏ sót lừa đảo nên dùng F2.

### 4.3 Macro-F1

Tính F1 **từng loại**, cộng lại, chia đều cho số loại. Tầng 2 Việt, SVM, test:

| Loại | F1 |
|---|---|
| Ngân hàng | 87,2 |
| Cơ quan nhà nước, tiện ích | 86,7 |
| Giao hàng | 88,9 |
| Việc làm | 93,3 |
| Đầu tư | 83,3 |
| Vay nợ | 66,7 |
| Trúng thưởng | 87,5 |
| Giả người quen | **0** |
| Khác | 90,9 |
| **Trung bình** | **76,1** |

Loại giả người quen chỉ có 3 tin nhưng vẫn kéo điểm xuống. Đó là mục đích: mọi loại được tính đều.

### 4.4 Liên hệ

| | Tính từ | Dùng ở |
|---|---|---|
| F2 | P và R của riêng lớp lừa đảo | Chọn mô hình tầng 1 |
| Macro-F1 | F1 của mọi loại, lấy trung bình | Chọn mô hình tầng 2 |

F2 và macro-F1 **không tính ra nhau**. Cả hai đều bắt đầu từ P và R. Không so điểm F2 với điểm macro-F1.

### 4.5 Điểm dùng để chọn

| | NB | SVM | CharCNN |
|---|---|---|---|
| Tầng 1: F2 lừa đảo, validation | 92,3 | **93,6** | 92,9 |
| Tầng 2 Việt: macro-F1 trung bình 5 lượt | 70,2 | **79,5** | 61,9 |
| Tầng 2 Anh: macro-F1 trung bình 5 lượt | 75,8 | **82,0** | 78,0 |

Số 76,1 ở mục 4.3 là điểm test, chỉ để báo cáo. Số 79,5 là điểm dùng để chọn.

SVM không thắng mọi nơi:

- Test tiếng Việt tầng 1: CharCNN bắt 84,6%, SVM 67,3%. Nhưng CharCNN báo nhầm 11,9%, SVM 3,3%.
- Tầng 2 Anh trên SmishX: NB 58,8, SVM 56,3.
- 189 tin tiếng Anh đã rà: ba mô hình gần hòa.

Vẫn giữ SVM vì tiêu chí đặt trước. Xem test rồi mới chọn là chọn theo đáp án.

## Phần 5. Kết quả và hạn chế (4 phút)

- F2 tầng 1 trên test: gộp 91,9; tiếng Anh 93,0; tiếng Việt 69,9.
- Rà 200 tin test tiếng Anh: đổi 41 nhãn, bỏ 11 tin. Trên 189 tin còn lại, F2 của SVM từ 95,1 còn 87,2.
  Nhãn do AI đề xuất; một thành viên đã xem qua và đồng ý (03/12), không đổi nhãn nào.
- Zalo/Messenger: bắt 2/14. Giọng người quen: 0/20.

### Vì sao "Your OTP is 482913…" bị gọi là lừa đảo?

Theo định nghĩa, đây là tin thường. Máy báo nhầm; nhóm không gắn nhãn tin này là lừa đảo.

1. Trong train tiếng Anh, 35 tin có chữ OTP: **32 mang nhãn lừa đảo, 3 tin thường**. Tất cả từ IMC25.
2. Tin giống nhất trong train: "… is your Amazon OTP. Do not share it with anyone." cũng mang nhãn **lừa đảo**.
3. Điểm lừa đảo: từ +0,82, ký tự +0,78, khởi đầu −0,79, tổng **+0,82**. Điểm tin thường: −1,00.
4. Cụm đẩy mạnh nhất: `share it`, `share`, `otp is`, `your`.
5. Bản tiếng Việt "Ma OTP cua ban la 482913…" được đoán đúng là tin thường. Tìm rộng hơn (cả "verification code"),
   train tiếng Việt có 169 tin thường và 8 tin lừa đảo.

Vậy bằng chứng chỉ mạnh về **nhãn và thành phần dữ liệu IMC25**. Muốn khẳng định nguyên nhân thì phải sửa nhãn, train lại và thử lại.

## Phần 6. Bạn ấy giảng lại (3–5 phút)

- [ ] Dữ liệu từ đâu, ba vấn đề và cách sửa
- [ ] TF-IDF cân, SVM học trọng số
- [ ] F1, F2, macro-F1 khác nhau thế nào
- [ ] SVM thắng theo tiêu chí nhưng không thắng mọi nơi
- [ ] Vì sao không chỉ nói 91,9
- [ ] Vì sao tin OTP bị báo nhầm

## Ghi nhớ: F2 và macro-F1

| | Tầng 1 | Tầng 2 (Việt 9 loại, Anh 6 loại) |
|---|---|---|
| Độ đo để chọn | F2 của lớp lừa đảo | Macro-F1 |
| Chấm trên | Validation | Trung bình 5 lượt CV trên train + validation |
| Lý do | Sợ bỏ sót lừa đảo | Loại ít tin cũng phải được tính đều |
| SVM | 93,6 | Việt 79,5; Anh 82,0 |

**F2**

- Nghiêng về Recall, nhưng vẫn tính báo nhầm.
- Bỏ sót nguy hiểm cho người dùng, và tầng 2 không cứu được tin đã bị bỏ sót.
- Là thước đo để chọn. NB và SVM không dùng F2 khi học. CharCNN dùng F2 để quyết định dừng ở vòng nào.
- Không thấy lỗi ham ↔ spam. Trên test, F1 spam của SVM chỉ 56,6.
- Trên validation, SVM cũng đứng đầu F1 lừa đảo (94,9), macro-F1 (86,6), MCC (0,872) và Accuracy (93,1).
- Trên test gộp, SVM **không** đứng đầu macro-F1: NB 79,5, SVM 78,9, CharCNN 78,8.

**Macro-F1**

- Tính F1 từng loại rồi lấy trung bình. Mỗi loại một phiếu, dù nhiều hay ít tin.
- Accuracy thì mỗi tin một phiếu, nên loại nhiều tin lấn át.
- Mặt trái: loại quá ít tin làm điểm dao động. SmishX có 1 tin giả người quen, đoán sai, điểm còn 56,3. Bỏ loại này là 67,5.

**Câu nói:** "Tầng 1 sợ bỏ sót nên dùng F2. Tầng 2 cần đều các loại nên dùng macro-F1. Không so hai điểm này với nhau."

## Thử SVM: chỉ từ, chỉ ký tự, cả hai (03/12)

Lệnh: `py -3.11 scripts/svm_ablation.py`. Các mốc khớp số chính thức. Chỉ để giải thích, không đổi mô hình.

| | NB chỉ từ | SVM chỉ từ | SVM chỉ ký tự | SVM cả hai |
|---|---|---|---|---|
| Tầng 1: F2 validation | 92,3 | 93,6 | 92,9 | 93,6 |
| Tầng 1: F2 phần Việt | 47,6 | 86,3 | 81,8 | 89,9 |
| Tầng 1: F2 phần Anh | 93,3 | 93,8 | 93,1 | 93,7 |
| Tầng 1: macro-F1 | 83,4 | 85,9 | 85,3 | 86,6 |
| Tầng 1: báo nhầm | 6,0 | 4,9 | 4,9 | 4,2 |
| Tầng 2 Việt: macro-F1 CV | 70,2 ± 4,5 | 78,3 ± 5,4 | 77,6 ± 4,2 | 79,5 ± 4,6 |
| Tầng 2 Anh: macro-F1 CV | 75,8 ± 1,7 | 80,6 ± 1,2 | 81,5 ± 1,4 | 82,0 ± 1,2 |

1. Cùng chỉ xem từ, SVM hơn NB ở cả ba phần. SVM thắng không chỉ nhờ xem thêm ký tự.
2. Thêm ký tự lợi ít. F2 tầng 1 không đổi (93,6), nhưng phần Việt và báo nhầm tốt hơn một chút. Phần Việt chỉ có 56 tin lừa đảo, nên có thể do may rủi.
3. Cả hai không thua kiểu nào ở các điểm dùng để chọn, nên giữ cách đang dùng.

**Câu nói:** "SVM hơn NB kể cả khi cùng chỉ xem từ. Thêm ký tự chỉ cải thiện nhẹ."
