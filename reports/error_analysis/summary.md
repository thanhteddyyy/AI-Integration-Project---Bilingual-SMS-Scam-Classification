# Phân tích lỗi – số liệu (sinh tự động bởi `scripts/error_analysis.py`)

Tầng 1 = `artifacts/bilingual/svm`, tầng 2 = SVM, dự đoán ngoài fold của CV 5 lượt theo khuôn (cùng cách chia với `train_tier2.py`). Khoảng trong ngoặc vuông là khoảng tin cậy Wilson 95%.

## T1-a. Loại lỗi theo nguồn

| split | source | rows | errors | scam→legi | scam→spam | legi→scam | spam→scam | spam→legi | legi→spam |
|---|---|---|---|---|---|---|---|---|---|
| validation | imc25 | 2431 | 220 | 66 | 85 | 15 | 40 | 10 | 4 |
| validation | sms_phishing | 743 | 26 | 0 | 11 | 4 | 2 | 5 | 4 |
| validation | spamscam_train | 283 | 15 | 5 | 1 | 0 | 2 | 5 | 2 |
| validation | vie_sms_dev | 429 | 8 | 0 | 0 | 2 | 0 | 3 | 3 |
| test | imc25 | 2102 | 216 | 67 | 74 | 15 | 39 | 13 | 8 |
| test | sms_phishing | 727 | 41 | 2 | 7 | 7 | 16 | 5 | 4 |
| test | spamscam_test | 565 | 159 | 30 | 4 | 11 | 4 | 90 | 20 |
| external_test | smishx | 1023 | 128 | 8 | 17 | 52 | 33 | 5 | 13 |
| external_test | vi_crawl | 24 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| external_test | vie_sms_holdout | 2870 | 79 | 0 | 0 | 28 | 0 | 38 | 13 |

## T1-b. Lừa đảo tiếng Việt bị bỏ sót

### Theo giọng văn

| set | personal | rows | caught | recall |
|---|---|---|---|---|
| Tuấn test | giọng tổ chức/thông báo | 94 | 70 | 74.5 [64.8–82.2] |
| Tuấn test | giọng cá nhân | 10 | 0 | 0.0 [0.0–27.8] |
| crawl đợt 1–2 (đầy đủ) | giọng tổ chức/thông báo | 34 | 30 | 88.2 [73.4–95.3] |
| crawl đợt 1–2 (đầy đủ) | giọng cá nhân | 10 | 0 | 0.0 [0.0–27.8] |

### Theo hành động kẻ gian yêu cầu (chỉ tin giọng tổ chức/thông báo)

| action | rows | caught | recall |
|---|---|---|---|
| bấm link | 63 | 54 | 85.7 [75.0–92.3] |
| chuyển tiền vào STK | 24 | 16 | 66.7 [46.7–82.0] |
| gọi điện / nhắn Zalo | 31 | 22 | 71.0 [53.4–83.9] |
| không có yêu cầu rõ | 10 | 8 | 80.0 [49.0–94.3] |

### Theo loại lừa đảo

| set | scam_type | rows | caught | recall |
|---|---|---|---|---|
| Tuấn test | banking_finance | 35 | 21 | 60.0 [43.6–74.4] |
| Tuấn test | delivery_logistics | 5 | 4 | 80.0 [37.6–96.4] |
| Tuấn test | gov_utility_services | 16 | 12 | 75.0 [50.5–89.8] |
| Tuấn test | investment | 1 | 0 | 0.0 [0.0–79.3] |
| Tuấn test | job_task_scam | 11 | 10 | 90.9 [62.3–98.4] |
| Tuấn test | loan_debt | 8 | 6 | 75.0 [40.9–92.9] |
| Tuấn test | prize_lottery | 22 | 17 | 77.3 [56.6–89.9] |
| Tuấn test | social_impersonation | 6 | 0 | 0.0 [0.0–39.0] |
| crawl đợt 1–2 (đầy đủ) | banking_finance | 8 | 8 | 100.0 [67.6–100.0] |
| crawl đợt 1–2 (đầy đủ) | delivery_logistics | 6 | 5 | 83.3 [43.6–97.0] |
| crawl đợt 1–2 (đầy đủ) | gov_utility_services | 10 | 10 | 100.0 [72.2–100.0] |
| crawl đợt 1–2 (đầy đủ) | loan_debt | 1 | 1 | 100.0 [20.7–100.0] |
| crawl đợt 1–2 (đầy đủ) | other_scam | 12 | 5 | 41.7 [19.3–68.0] |
| crawl đợt 1–2 (đầy đủ) | prize_lottery | 2 | 1 | 50.0 [9.5–90.5] |
| crawl đợt 1–2 (đầy đủ) | social_impersonation | 5 | 0 | 0.0 [0.0–43.4] |

### Tin bị bỏ sót (tất cả bị đoán là gì)

| dự đoán | số tin |
|---|---|
| legitimate | 44 |
| spam | 4 |

| set | scam_type | personal | prediction | text |
|---|---|---|---|---|
| Tuấn test | banking_finance | False | legitimate | VCB Digibank trân trọng thông báo đến quý khách đăng nhập vletcombank.com để nân cấp tính năng mới để không bị ảnh hưởng đến việc sử dụng c… |
| Tuấn test | prize_lottery | False | spam | Dang ky va nhan ngay 380.000, cong them uu dai hoan tien 200% cho khoan tien gui dau tien. https://fg68888.com/?pid=[NUMBER] |
| Tuấn test | gov_utility_services | False | legitimate | Phương tiện biển số [MONEY]-343.34 của bạn vi phạm tốc độ, mức phạt [MONEY]. Tra cứu và nộp phạt, liên hệ [NUMBER]. |
| Tuấn test | banking_finance | False | legitimate | Cần người cho thuê tài khoản ngân hàng, 5-[MONEY]/tháng, an toàn. Quan tâm nhắn Zalo [NUMBER] trao đổi. |
| Tuấn test | social_impersonation | True | legitimate | Con đang cấp cứu ở bệnh viện sau tai nạn, cần đóng viện phí gấp [MONEY]. Bố/mẹ chuyển ngay vào STK [NUMBER] ACB giúp con, số con bị hỏng rồ… |
| Tuấn test | loan_debt | False | legitimate | Bạn là người bảo lãnh khoản vay của Quân đã bể nợ. Gọi [NUMBER] ngay để xử lý, tránh bị khởi kiện. |
| Tuấn test | banking_finance | False | legitimate | Để hủy giao dịch lạ, đọc mã [NUMBER] cho nhân viên ngân hàng đang gọi cho bạn. Tuyệt đối không tắt máy giữa chừng. |
| Tuấn test | banking_finance | False | legitimate | Bên em là kế toán cty, lỡ chuyển dư [MONEY] cho anh/chị. Phiền chuyển lại giúp em qua số 2440354201037 (VPBank) ạ, em cảm ơn. |
| Tuấn test | banking_finance | False | legitimate | Chào bạn, mình lỡ tay chuyển nhầm [MONEY] vào tài khoản của bạn. Bạn kiểm tra giúp và hoàn lại vào STK [NUMBER] BIDV nhé, cảm ơn bạn nhiều. |
| Tuấn test | banking_finance | True | legitimate | Anh ơi em đang kẹt viện phí cho mẹ [MONEY], mai em gửi lại liền. Anh chuyển gấp giúp em số [NUMBER] Techcombank với, em cảm ơn anh nhiều. |
| Tuấn test | banking_finance | False | legitimate | Bên em là kế toán cty, lỡ chuyển dư [MONEY] cho anh/chị. Phiền chuyển lại giúp em qua số [NUMBER] (Techcombank) ạ, em cảm ơn. |
| Tuấn test | prize_lottery | False | legitimate | Số thuê bao của quý khách may mắn nằm trong danh sách nhận quà tri ân: 1 xe máy SH hoặc [MONEY] tiền mặt. Liên hệ [NUMBER] để làm thủ tục. |
| Tuấn test | gov_utility_services | False | legitimate | Phương tiện biển số 51B-967.11 của bạn vi phạm tốc độ, mức phạt [MONEY]. Tra cứu và nộp phạt, liên hệ [NUMBER]. |
| Tuấn test | banking_finance | True | legitimate | Anh ơi em kẹt tiền viện phí cho mẹ [MONEY], lát em gửi lại. Anh chuyển gấp giúp em số 6510133103003 Vietcombank với, đang gấp lắm. |
| Tuấn test | banking_finance | False | legitimate | Bên em là kế toán cty, lỡ chuyển dư [MONEY] cho anh/chị. Phiền chuyển lại giúp em qua số [NUMBER] (Sacombank) ạ, em cảm ơn. |
| Tuấn test | social_impersonation | True | legitimate | Mẹ ơi con bị tạm giữ ở đồn, thầy giáo nói cần [MONEY] lo việc gấp, mẹ chuyển vào [NUMBER] (Sacombank) đừng gọi con nha. |
| Tuấn test | social_impersonation | True | legitimate | Sếp nhờ chút: anh đang họp không tiện nghe máy, em chuyển tạm [MONEY] cho đối tác vào STK 0787298149484 Vietinbank, lát anh hoàn lại. |
| Tuấn test | social_impersonation | True | legitimate | Mẹ ơi con làm rớt điện thoại xuống nước rồi, đây là số bạn con. Con cần đóng học phí gấp [MONEY], mẹ chuyển giúp con vào STK [NUMBER] Sacom… |
| Tuấn test | banking_finance | False | legitimate | Chào bạn, mình lỡ tay chuyển nhầm [MONEY] vào tài khoản của bạn. Bạn kiểm tra giúp và hoàn lại vào STK [NUMBER] VPBank nhé, cảm ơn bạn nhiề… |
| Tuấn test | investment | False | legitimate | Nhóm tư vấn chứng khoán miễn phí của thầy đang mở thêm slot, tỉ lệ khuyến nghị thắng cao. Anh/chị quan tâm thêm Zalo [NUMBER] để vào nhóm t… |
| Tuấn test | loan_debt | False | legitimate | Bạn là người bảo lãnh khoản vay của Tâm đã bể nợ. Gọi [NUMBER] ngay để xử lý, tránh bị khởi kiện. |
| Tuấn test | social_impersonation | True | legitimate | Mẹ ơi con bị tạm giữ ở đồn, thầy giáo nói cần [MONEY] lo việc gấp, mẹ chuyển vào [NUMBER] (ACB) đừng gọi con nha. |
| Tuấn test | gov_utility_services | False | legitimate | [Viettel] Thuê bao của quý khách chưa chuẩn hóa thông tin theo quy định, sẽ bị khóa 1 chiều sau [TIME]. Vui lòng gọi [NUMBER] để cập nhật. |
| Tuấn test | banking_finance | True | legitimate | Anh ơi em kẹt tiền viện phí cho mẹ [MONEY], lát em gửi lại. Anh chuyển gấp giúp em số 2021605224124 Sacombank với, đang gấp lắm. |
| Tuấn test | social_impersonation | True | legitimate | Sếp nhờ chút: anh đang họp không tiện nghe máy, em chuyển tạm [MONEY] cho đối tác vào STK [NUMBER] VPBank, lát anh hoàn lại. |
| Tuấn test | delivery_logistics | False | legitimate | Đơn hàng [NUMBER] đang giữ tại bưu cục do thiếu cước [MONEY]. Vui lòng thanh toán vào STK [NUMBER] (ACB) trước [TIME] hôm nay để được giao. |
| Tuấn test | job_task_scam | False | legitimate | Phí kích hoạt tài khoản nhận hoa hồng là [MONEY], chuyển vào [NUMBER] (BIDV). Sau khi nạp bạn nhận lại gấp đôi. |
| Tuấn test | banking_finance | True | legitimate | Anh ơi em đang kẹt viện phí cho mẹ [MONEY], mai em gửi lại liền. Anh chuyển gấp giúp em số [NUMBER] TPBank với, em cảm ơn anh nhiều. |
| Tuấn test | prize_lottery | False | spam | DANG KY TAI KHOAN NAP DAU 50 NHAN 50 nk99hv.com |
| Tuấn test | gov_utility_services | False | legitimate | Sáng mai 9/8 - [TIME] lên trụ sở Phòng An ninh Chính trị nội bộ CATP Hà Nội (27 [NAME] - Hoàn Kiếm) làm việc liên quan chỗ trang web nhé. A… |
| Tuấn test | banking_finance | False | legitimate | VP: Diem Diamond cua quy khach dang sap het han. Vui long doi diem tai diem- diamond-vp-bank.com |
| Tuấn test | banking_finance | False | legitimate | VP: Điểm Diamond sắp đến hạn. Truy cập vp-diamond-vn-diem.com |
| Tuấn test | prize_lottery | False | spam | Chao Don WorldCup [NUMBER], Tang Tan Thu Hau Bao Khung Khi Dang Ky: https://c.v8ab11.com Nap Dau [MONEY] Tang [MONEY], Nap [MONEY] Tang [MO… |
| Tuấn test | prize_lottery | False | spam | Dang Ky Ngay Tang Ban Ma Code [MONEY] [leotfooqcdyo] Tham Gia Ngay: IDEbpy.Bidvux.com |
| crawl đợt 1–2 (đầy đủ) | other_scam | False | legitimate | Bà ơi tui ck bà trước 100 nhen. Đợi cty tui check xong tui hướng dẫn bà làm nha. Xong rùi tui ck 100 còn lại nghen K nợ nần, k gửi link, k … |
| crawl đợt 1–2 (đầy đủ) | other_scam | False | legitimate | HUIT chúc mừng bạn đã trúng tuyển chính thức. Mời bạn đến HUIT nhập học từ [DATE] đến [TIME] ngày [DATE]/[MONEY] thời HUIT tặng ngay ưu đãi… |
| crawl đợt 1–2 (đầy đủ) | social_impersonation | True | legitimate | Tài khoản còn đủ [MONEY] ko (không) cho mượn chuyển vào số này có tí việc. Sáng mai gởi lại được không |
| crawl đợt 1–2 (đầy đủ) | social_impersonation | True | legitimate | Tài khoản còn đủ [MONEY] đó không Mượn tạm cọc đất tí 3h chiều gửi lại , tk còn tiền mà chuyển cứ hoàn về |
| crawl đợt 1–2 (đầy đủ) | delivery_logistics | False | legitimate | Đơn hàng số VN99876395512 của bạn đã đến kho nhưng không thể giao do địa chỉ không đầy đủ. Cập nhật https://vietteltelecomshop.cfd/vn |
| crawl đợt 1–2 (đầy đủ) | social_impersonation | True | legitimate | Có đủ [MONEY] đồng không, cho mượn tạm có việc. Sáng mai gửi lại được không? |

## T1-c. Lối tắt "link lạ = scam" (X4)

### Quan sát (test + external)

| ngôn ngữ | nhãn thật | có link | số tin | bị đoán scam |
|---|---|---|---|---|
| en | legitimate | không | 1194 | 2.5 [1.8–3.6] |
| en | legitimate | có | 68 | 64.7 [52.8–75.0] |
| en | scam | không | 1132 | 90.1 [88.2–91.7] |
| en | scam | có | 989 | 93.6 [91.9–95.0] |
| en | spam | không | 142 | 23.2 [17.1–30.8] |
| en | spam | có | 327 | 16.8 [13.2–21.3] |
| vi | legitimate | không | 2869 | 0.7 [0.5–1.1] |
| vi | legitimate | có | 166 | 11.4 [7.5–17.2] |
| vi | scam | không | 73 | 61.6 [50.2–71.9] |
| vi | scam | có | 53 | 83.0 [70.8–90.8] |
| vi | spam | không | 162 | 0.6 [0.1–3.4] |
| vi | spam | có | 136 | 2.2 [0.8–6.3] |

### Phản thực tế: chỉ đổi phần link (trên các tin model đang đoán đúng)

| phép thử | số tin | kết quả đổi |
|---|---|---|
| VI scam có link: bỏ link → hết scam | 44 | 11.4 [5.0–24.0] |
| VI scam có link: đổi sang tên miền CHÍNH THỐNG → hết scam | 44 | 2.3 [0.4–11.8] |
| VI ham không link: thêm link LẠ → thành scam | 2835 | 29.9 [28.2–31.6] |
| VI ham không link: thêm link CHÍNH THỐNG → thành scam | 2835 | 3.2 [2.7–4.0] |
| VI ham có link: đổi sang tên miền LẠ → thành scam | 128 | 19.5 [13.6–27.2] |
| VI spam không link: thêm link LẠ → thành scam (đúng theo X4) | 93 | 16.1 [10.0–24.9] |
| EN scam có <URL>: bỏ <URL> → hết scam | 926 | 3.5 [2.5–4.8] |
| EN ham không link: thêm <URL> → thành scam | 1153 | 5.4 [4.2–6.8] |

Tên miền lạ dùng thử: vcb-xacminh.top, csgt-gov.xyz, nhanqua24h.vip, evn-hoadon.cc, vietcombank-vn.online. Tên miền chính thống: vietcombank.com.vn, csgt.vn, shopee.vn, evn.com.vn, dichvucong.gov.vn.

### Tin tiếng Anh thật (ham) có link bị đoán scam

| source_dataset | rows | scam | bị đoán scam |
|---|---|---|---|
| imc25 | 9 | 6 | 66.7 [35.4–87.9] |
| smishx | 58 | 38 | 65.5 [52.7–76.4] |
| sms_phishing | 1 | 0 | 0.0 [0.0–79.3] |

- Ref. your booking <DATE_TIME> LPG cylinder was delivered on <DATE_TIME> . Click <URL> to install new Hello BPCL app for booking your next refill & more
- Refill booking no: <URL> dist clrd Booking upto <URL> y on and get upto Rs 900 back. <URL> TnC. BPCL @PayTmcare reply We request you to kindly share the offer …
- Ref. your booking <DATE_TIME> , LPG cylinder was delivered on <DATE_TIME> . Click <URL> to install new Hello BPCL app for booking your next refill & more
- VIDEOPINDW service has been renewed on your Airtel Mobile@Rs30 for <URL> deactivate, Call or SMS STOP to <NUMBER> .
- RM9 Your iflix <DATE_TIME> subscription has been renewed. Next renewal on <DATE_TIME> . RM0 <DATE_TIME> unlimited access to thousands of TV shows, movies & mor…
- "Tata Sky is now Tata Play!! Tata Play ID <NUMBER> Recharge Amt Rs 103 New A/c balance Rs 305 <DATE_TIME> charges Rs 180 Next due date <DATE_TIME> Click <URL> …
- Shipped: Your Amazon packagewith Old Spice High EnduranceDeodorant, Pure Sport, 3.0 oz,5... will be delivered Tue, May24. Track at <URL>
- Arriving Today: Your Amazon package with Old Spice High Endurance Deodorant,PureSport, 3.0 oz,.. will be delivered by <DATE_TIME> . Track at <URL>
- Biometric authentication is enabled for Kotak Bank Mobile Banking App on CPH2139 for CRN xx8418. To report fraud, click <URL>
- Alert! After successful mobile no. verification, Kotak Bank App has been activated for CRN xx8418 on CPH2139. If not you, REPORT FRAUD on <URL>
- 90% daily data quota used as on 03-May-22 <DATE_TIME> . Jio Number : <PHONE> For tips on how to manage data quota effectively, click <URL> If you do not have a…
- 100% of daily <DATE_TIME> GB data quota exhausted as on 28-Apr-22 <DATE_TIME> . Jio Number : <PHONE> Daily high speed data quota will be restored on 29-Apr-22 …

## T1-d. Vì sao test tiếng Anh tốt hơn SmishX

Độ giống = cosine TF-IDF cụm ký tự 3–5 giữa mỗi tin scam và tin scam tiếng Anh **giống nhất** trong train.

| nguồn | số scam | độ giống TB | ≥ 0,8 (gần như đã thấy) | recall khi giống 0–0.5 | recall khi giống 0.5–0.8 | recall khi giống 0.8–1 |
|---|---|---|---|---|---|---|
| imc25 | 4143 | 0.52 | 15.5 | 88.1 [86.7–89.4] | 98.2 [97.3–98.8] | 100.0 [99.4–100.0] |
| sms_phishing | 100 | 0.47 | 7.0 | 66.7 [54.1–77.3] | 100.0 [89.6–100.0] | 100.0 [64.6–100.0] |
| smishx | 163 | 0.36 | 3.1 | 83.9 [76.9–89.1] | 85.7 [65.4–95.0] | 100.0 [56.6–100.0] |

## T1-e. Chênh lệch điểm SVM (margin) và độ chính xác – tầng 1 (test + external)

| chênh lệch (margin) | số tin | tỉ lệ tin | độ chính xác |
|---|---|---|---|
| 0–0.3 | 371 | 5.1 | 51.5 [46.4–56.5] |
| 0.3–0.6 | 380 | 5.2 | 66.6 [61.7–71.1] |
| 0.6–1 | 567 | 7.8 | 77.8 [74.2–81.0] |
| ≥ 1 | 5993 | 82.0 | 96.8 [96.3–97.2] |

## T2-a. Tầng 2 – các cặp lớp bị nhầm (ngoài fold, train+val)

Tổng 524 tin, sai 105.

| label_level_1 | prediction | số tin | % lỗi |
|---|---|---|---|
| gov_utility_services | prize_lottery | 10 | 9.5 |
| other_scam | gov_utility_services | 10 | 9.5 |
| banking_finance | loan_debt | 9 | 8.6 |
| gov_utility_services | banking_finance | 6 | 5.7 |
| other_scam | investment | 6 | 5.7 |
| gov_utility_services | other_scam | 6 | 5.7 |
| investment | other_scam | 5 | 4.8 |
| banking_finance | gov_utility_services | 5 | 4.8 |
| banking_finance | social_impersonation | 5 | 4.8 |
| loan_debt | banking_finance | 5 | 4.8 |
| other_scam | loan_debt | 4 | 3.8 |
| other_scam | banking_finance | 3 | 2.9 |

### Ma trận nhầm lẫn (hàng = thật, cột = dự đoán)

| thật \ đoán | banking_finance | gov_utility_services | delivery_logistics | job_task_scam | investment | loan_debt | prize_lottery | social_impersonation | other_scam |
|---|---|---|---|---|---|---|---|---|---|
| banking_finance | 92 | 5 | 0 | 2 | 1 | 9 | 3 | 5 | 0 |
| gov_utility_services | 6 | 62 | 0 | 0 | 2 | 2 | 10 | 0 | 6 |
| delivery_logistics | 2 | 1 | 23 | 0 | 0 | 0 | 1 | 0 | 0 |
| job_task_scam | 2 | 0 | 0 | 43 | 0 | 0 | 2 | 0 | 0 |
| investment | 1 | 0 | 0 | 0 | 36 | 0 | 0 | 0 | 5 |
| loan_debt | 5 | 0 | 0 | 1 | 0 | 15 | 0 | 0 | 2 |
| prize_lottery | 2 | 2 | 0 | 0 | 1 | 0 | 82 | 0 | 0 |
| social_impersonation | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 19 | 0 |
| other_scam | 3 | 10 | 0 | 1 | 6 | 4 | 1 | 1 | 47 |

### Ví dụ lỗi và các từ đẩy về lớp sai

**gov_utility_services → prize_lottery**

- [M0BlF0NE-Sim] Kho sim số đẹp phong thủy, tam hoa, thần tài xả kho đồng giá [MONEY]/sim miễn phí ship toàn quốc. Chọn số ngay kẻo lỡ số vip b nhé: http://mobif…  ← *kẻo, ngay kẻo, giá money, giá, quốc*
- Để nhận tiền hoàn thuế [MONEY], bạn cần chuyển trước phí xử lý [MONEY] vào STK [NUMBER] (Sacombank) chủ TK HÙNG. Sau 15p tiền sẽ về.  ← *money, nhận, tiền, hoàn, để nhận*
- Để nhận tiền hoàn thuế [MONEY], bạn cần chuyển trước phí xử lý [MONEY] vào STK 6715500173396 (Techcombank) chủ TK PHƯƠNG. Sau 15p tiền sẽ về.  ← *money, nhận, tiền, hoàn, để nhận*
- Để nhận tiền hoàn thuế [MONEY], bạn cần chuyển trước phí xử lý [MONEY] vào STK [NUMBER] (VPBank) chủ TK NAM. Sau 15p tiền sẽ về.  ← *money, nhận, nam, tiền, hoàn*

**other_scam → gov_utility_services**

- [ThaoDuoc_ChinhHieu] Bài thuốc nam gia truyền đặc trị dứt điểm các bệnh xương khớp, gút, tiểu đường, hiệu quả sau 1 liệu trình khg tác dụng phụ. Tư vấn: http:/…  ← *gia, nam, vn, đường, sau*
- Apple Inc, iPhone 13 Pro Max Sierra Blue cua ban da duoc dinh vi hom nay luc [TIME] ΑΜ. Xem vi tri tai: ICloud.co/2k610s Ho Tro Apple  ← *tro, ho, vi, duoc, ho tro*
- Yeu cau cong dan co sdt nay vao phan mem xac minh so lieu so ho khau dien tu vi co lien quan den vu an kinh te. Tai app tai: [http://bocongan.apk-chinhphu.cc]  ← *ho, co, so, chinhphu, dan*
- [Vietnam_Alrlines] Thông báo: Chuyến bay [NUMBER] của quý khách bị thay đổi lịch trình do điều kiện thời tiết xấu. Xác nhận đổi vé miễn phí hoặc hoàn tiền: htt…  ← *thông, lich, do, lịch, thông báo*

**banking_finance → loan_debt**

- TB: Anh/Chị [NAME] khong tu giac thanh toan [NUMBER]. sau [TIME] se lien he ban be, danh ba, dong nghiep. Moi anh huong danh du, uy tin tu chiu Link Thanh toán…  ← *thanh, uy tin, name, toan, thanh toan*
- Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK [NUMBER] Vietcombank để giải ngân ngay.  ← *vay, khoản vay, giải ngân, giải, ngân*
- Khoản vay [MONEY] của bạn đã được phê duyệt. Vui lòng đóng phí bảo hiểm khoản vay [MONEY] vào STK [NUMBER] Agribank để giải ngân trong hôm nay.  ← *vay, khoản vay, giải ngân, giải, ngân*
- Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK [NUMBER] BIDV để giải ngân ngay.  ← *vay, khoản vay, giải ngân, giải, ngân*

**gov_utility_services → banking_finance**

- Ma OTP cua ban la: 455171. De xac minh so dien thoai nay thuoc tai khoan của ban vui long xac thuc tai https://evn.io.vn/?wa=U2FsdGVkX1+VZkgg1pdKEWDn8eKOuHd7Nk…  ← *vn, otp, xac thuc, cua, tai khoan*
- Nhà 51/9 dg 475. Anh còn ở ko. Anh xác minh lại em Dũng công an khu vực. Ko phải lừa đảo cung cấp thông tin em cái.???  ← *em, anh, phải, xác minh, lại*
- [Cuc_VienThong] Cảnh báo: Thuê bao của bạn sẽ bị KHÓA THÔNG TIN 2 CHIỀU sau [TIME] nữa do chưa chuẩn hóa sinh trắc học khuôn mặt. Cập nhật ngay: http://chuanho…  ← *sau time, bị khóa, bị, cập nhật, chiều*
- [Viettel] Thuê bao của quý khách chưa chuẩn hóa thông tin theo quy định, sẽ bị khóa 1 chiều sau [TIME]. Vui lòng gọi [NUMBER] để cập nhật.  ← *quý khách, quý, sau time, bị khóa, bị*

**other_scam → investment**

- [SaiGon_To_urist] Cáo lỗi! Hệ thống đặt tour trực tuyến gặp sự cố đồng bộ chữ ký số khiến hợp đồng du lịch Tết của bạn bị treo. Đề nghị đăng nhập ký lại khẩn c…  ← *đồng, hợp đồng, hợp, hopdong, ký*
- [Travel0ka_HĐ] Cảnh báo bảo mật: Hợp đồng bảo hiểm du lịch quốc tế đi kèm mã đặt chỗ của bạn chưa được xác thực bằng CCCD chip. Vào hoàn tất trước giờ bay: htt…  ← *hợp đồng, hợp, đồng, hopdong, top*
- [BĐS_ĐấtNền] Mở bán đất nền sổ đỏ thổ cư ngay cạnh khu công nghiệp lớn, giá chỉ [MONEY]/nền, chiết khấu ngay 2 chỉ vàng cho khách cọc hnay. Xem vị trí: http://…  ← *mở, dautu, vàng, công, khu*
- [Pj_N_etwork_HĐ] Cổng ký kết hợp đồng điện tử đồng thuận đổi Pi lấy tài sản/bất động sản chính thức mở cho các tiên phong Việt Nam. Vào ký xác nhận ví tại: [ht…  ← *mở, đồng, động, hợp đồng, hợp*

**gov_utility_services → other_scam**

- PHONG PHAP LY tu UBND BEN TRE Chung toi tiep nhan ho so vi pham cua Ong/Ba [NAME] sn [DATE] tu ben cho vay. Yeu cau ong ba chuan bi hinh chan dung 3x4, CCCD ga…  ← *de, ho, vi, time, co*
- Sáng mai 9/8 - [TIME] lên trụ sở Phòng An ninh Chính trị nội bộ CATP Hà Nội (27 [NAME] - Hoàn Kiếm) làm việc liên quan chỗ trang web nhé. A là Thiếu tá [NAME] …  ← *trang, time, sở, trang web, an*
- He thong da ghi nhan ho so vi pham giao thong cua ban. Hay nop phat kip thoi de khong phai tra chi phi bo sung. https://sw.run/I7RRn  ← *de, ho, vi, bo, he*
- [FPT_Tele¢om] Hợp đồng mạng Internet cáp quang của gia đình bạn sắp hết hạn ưu đãi. Đăng ký gia hạn gói combo giá rẻ giảm 50% chỉ hôm nay: http://fpt.lich-baot…  ← *lich, gia, giảm, 50, hợp*

### Margin và độ chính xác – tầng 2

| chênh lệch (margin) | số tin | tỉ lệ tin | độ chính xác |
|---|---|---|---|
| 0–0.3 | 135 | 25.8 | 50.4 [42.0–58.7] |
| 0.3–0.6 | 120 | 22.9 | 81.7 [73.8–87.6] |
| 0.6–1 | 115 | 21.9 | 96.5 [91.4–98.6] |
| ≥ 1 | 154 | 29.4 | 92.2 [86.9–95.5] |

### Lát cắt

| lát cắt | nhóm | số tin | độ chính xác | % trong tổng lỗi |
|---|---|---|---|---|
| cách viết | có dấu | 392 | 78.3 [74.0–82.1] | 81.0 |
| cách viết | không dấu | 132 | 84.8 [77.8–90.0] | 19.0 |
| tên ngân hàng nhận tiền (ca ranh giới quy tắc 1) | chỉ nêu ngân hàng NHẬN tiền | 59 | 69.5 [56.9–79.7] | 17.1 |
| tên ngân hàng nhận tiền (ca ranh giới quy tắc 1) | không | 465 | 81.3 [77.5–84.6] | 82.9 |

### Lỗi mà model rất tự tin (margin ≥ 1): 12 tin – ứng viên nhãn sai, cần rà lại

| label_level_1 | prediction | margin | text |
|---|---|---|---|
| other_scam | investment | 1.47 | [Pj_N_etwork_HĐ] Cổng ký kết hợp đồng điện tử đồng thuận đổi Pi lấy tài sản/bất động sản chính thức mở cho các tiên phong Việt Na… |
| other_scam | investment | 1.43 | [Pj_N_etwork_HĐ] Cổng ký kết hợp đồng điện tử đồng thuận đổi Pi lấy tài sản bất động sản chính thức mở cho các tiên phong Việt Na… |
| banking_finance | loan_debt | 1.41 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK 2968612561544 ACB để giải ngân ngay. |
| banking_finance | loan_debt | 1.36 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK [NUMBER] BIDV để giải ngân ngay. |
| banking_finance | loan_debt | 1.31 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK 6123937403259 VPBank để giải ngân ngay. |
| banking_finance | loan_debt | 1.31 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK [NUMBER] TPBank để giải ngân ngay. |
| banking_finance | loan_debt | 1.26 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK 0779619162883 Sacombank để giải ngân ngay. |
| banking_finance | prize_lottery | 1.25 | [Zal0Pay_Care] Chúc mừng quý khách! Bạn nhận được gói quà tặng tri ân dành cho thành viên thân thiết trị giá [MONEY]. Nhận tiền m… |
| prize_lottery | banking_finance | 1.13 | VNPT: Quy khach co 6.[POINT] thuong sap het han hom nay. Hay doi diem tai vnptdiem.com truoc khi diem het han. |
| banking_finance | loan_debt | 1.12 | Khoản vay [MONEY] của bạn đã được phê duyệt. Vui lòng đóng phí bảo hiểm khoản vay [MONEY] vào STK [NUMBER] Sacombank để giải ngân… |
| banking_finance | loan_debt | 1.09 | Hồ sơ vay [MONEY] đã duyệt. Vui lòng nộp phí bảo hiểm khoản vay [MONEY] vào TK [NUMBER] Vietcombank để giải ngân ngay. |
| banking_finance | loan_debt | 1.07 | Khoản vay [MONEY] của bạn đã được phê duyệt. Vui lòng đóng phí bảo hiểm khoản vay [MONEY] vào STK [NUMBER] Agribank để giải ngân … |

## T2-b. Tầng 2 trên tin thật đợt 3 (external)

| sample_id | source_dataset | source_record_id | language | text_clean | label_level_1 | channel | tuan_family | split | in_tier2_train_family | group_id | subset | tier1_prediction | naive_bayes_prediction | svm_prediction | charcnn_prediction |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vi_crawl_a9e12b9133fa | vi_crawl_external | vi_crawl_a9e12b9133fa | vi | Gói giao dịch của anh nhận được là gói lợi nhuận cao số 6 có mức đầu tư vốn khởi đầu cần 50000 điểm giao dịch (tương đương với [MONEY] đồng… | banking_finance | messenger | False | external_test | False | crawl_fam_282 | new template | legitimate | investment | investment | prize_lottery |
| vi_crawl_c57b57783547 | vi_crawl_external | vi_crawl_c57b57783547 | vi | Quý khách đang thực hiện giao dịch nạp tiền điện tử trên hệ thống Ibanking với số tiền nhận là xxx triệu đồng. Mã OTP sẽ được xác nhận để h… | banking_finance | sms | False | external_test | False | crawl_fam_283 | new template | scam | gov_utility_services | prize_lottery | gov_utility_services |
| vi_crawl_cd3eb38e0d09 | vi_crawl_external | vi_crawl_cd3eb38e0d09 | vi | Western Union TB: ( MB BANK of Vietnam) : [NUMBER] : [NAME] : Nhận + [MONEY]. [DATE]. Mgd: [NUMBER]. Quý khách hàng nhận giao dịch nhận tiề… | banking_finance | sms | False | external_test | False | crawl_fam_284 | new template | scam | banking_finance | banking_finance | prize_lottery |
| vi_crawl_711bc07bc5cf | vi_crawl_external | vi_crawl_711bc07bc5cf | vi | Hóa đơn tiền điện tháng 1 chưa thanh toán. Điện lực sẽ cúp điện trong 2 giờ tới nếu không nhận được tiền | gov_utility_services | sms | False | external_test | False | crawl_fam_285 | new template | legitimate | gov_utility_services | gov_utility_services | gov_utility_services |
| vi_crawl_3c81ef67ddbd | vi_crawl_external | vi_crawl_3c81ef67ddbd | vi | Cảnh sát giao thông Việt Nam - Thông báo vi phạm giao thông Số vi phạm: [NUMBER] Ngày thông báo: 15 tháng 7 năm 2026 Kính gửi chủ xe: Hệ th… | gov_utility_services | sms | False | external_test | False | crawl_fam_286 | new template | scam | gov_utility_services | gov_utility_services | gov_utility_services |
| vi_crawl_4a36529bf3ca | vi_crawl_external | vi_crawl_4a36529bf3ca | vi | Thông báo: Phương tiện của bạn có vi phạm giao thông. Vui lòng truy cập https://csgt.bocongan.web.id/vn/ để tra cứu và nộp phạt. | gov_utility_services | sms | True | external_test | True | crawl_fam_238 | known template | scam | gov_utility_services | gov_utility_services | gov_utility_services |
| vi_crawl_126e74aeb134 | vi_crawl_external | vi_crawl_126e74aeb134 | vi | [Ngân hàng Techcombank] Thông báo. Ưu đãi có thời hạn!12.500 điểm thưởng thẻ tín dụng của bạn hết hạn hôm nay.Nhận ngay phần thưởng độc quy… | banking_finance | sms | True | external_test | True | crawl_fam_261 | known template | scam | banking_finance | banking_finance | banking_finance |
| vi_crawl_711bc07bc5cf_b | vi_crawl_external | vi_crawl_711bc07bc5cf_b | vi | Cục Thuế thông báo nợ thuế cuối năm 2025, đề nghị đóng phạt ngay để tránh bị cấm xuất cảnh dịp tết | gov_utility_services | sms | False | external_test | False | crawl_fam_287 | new template | scam | gov_utility_services | gov_utility_services | gov_utility_services |
| vi_crawl_a9e12b9133fa_b | vi_crawl_external | vi_crawl_a9e12b9133fa_b | vi | THÔNG BÁO GÓI QUỸ LỢI NHUẬN CAO MOMO PRO : GÓI QUỸ LỢI NHUẬN CAO SỐ 6 HỘI VIÊN : [NAME] MÃ THAM GIA : 63235C ĐÃ TRÚNG GIAO DỊCH GÓI QUỸ LỢI… | banking_finance | messenger | False | external_test | False | crawl_fam_288 | new template | scam | investment | investment | prize_lottery |
