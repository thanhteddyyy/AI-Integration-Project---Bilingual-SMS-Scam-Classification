# C1 – Nhận diện ngôn ngữ (vi / en)

Sinh bởi `scripts/train_langid.py`. Model: Naive Bayes trên cụm ký tự 1–3 (`char_wb`), bỏ ký hiệu che ([NUMBER], <URL>…), link, email, chữ số trước khi học (các thứ này khác nhau theo **nguồn**, không theo ngôn ngữ). Train: 15327 tin, gồm 4897 tin tiếng Việt được thêm bản **bỏ dấu**.

| Tập | Số tin | Accuracy | Recall vi | Recall en | Tiếng Việt bỏ dấu | Tin ngắn (≤ 30 ký tự) |
|---|---|---|---|---|---|---|
| validation | 3886 | 99.64 | 98.31 (n=712) | 99.94 (n=3174) | 97.89 | 97.56 (n=328) |
| test | 3394 | 99.50 | 97.70 (n=565) | 99.86 (n=2829) | 97.52 | 96.74 (n=184) |
| external_test | 3915 | 95.73 | 94.68 (n=2894) | 98.73 (n=1021) | 94.06 | 94.07 (n=1230) |

## Theo nguồn

| Tập | Nguồn | Số tin | Accuracy |
|---|---|---|---|
| validation | imc25 | 2431 | 99.92 |
| validation | sms_phishing | 743 | 100.00 |
| validation | spamscam_train | 283 | 99.65 |
| validation | vie_sms_dev | 429 | 97.44 |
| test | imc25 | 2102 | 99.86 |
| test | sms_phishing | 727 | 99.86 |
| test | spamscam_test | 565 | 97.70 |
| external_test | smishx | 1021 | 98.73 |
| external_test | vi_crawl | 24 | 100.00 |
| external_test | vie_sms_holdout | 2870 | 94.63 |

## Câu thử viết tay

| Tin | Mong đợi | Dự đoán | P(vi) |
|---|---|---|---|
| Tai khoan cua quy khach bi tam khoa, vui long xac thuc tai vcb-xacminh.com | vi | vi | 1.000 |
| Vietcombank: Ma OTP cua ban la 482913. Khong chia se ma nay. | vi | vi | 1.000 |
| Mẹ ơi con đang cấp cứu, chuyển giúp con 5 triệu vào STK 0123456789 | vi | vi | 1.000 |
| Chuc mung ban trung thuong iPhone 15, nhan tai bit.ly/abc | vi | vi | 1.000 |
| ok e | vi | vi | 0.721 |
| Your account has been locked. Verify now at secure-bank-login.com | en | en | 0.000 |
| Your OTP is 482913. Do not share it with anyone. | en | en | 0.000 |
| USPS: your package is on hold, update your address here | en | en | 0.000 |
| Congratulations! You won a $1000 Walmart gift card. Click to claim | en | en | 0.000 |
| Hi mum, I lost my phone, this is my new number | en | en | 0.000 |

## Tin đoán sai (198) – xem `artifacts/langid/errors.csv`

- [validation/imc25] nhãn en → đoán vi: J6t <URL> . ⚡ 279
- [validation/imc25] nhãn en → đoán vi: HNY22
- [validation/spamscam_train] nhãn vi → đoán en: [iCl0ud_Mail] Alert: Your Apple ID cloud storage is full, and sync services have been suspended. Click here to
- [validation/vie_sms_dev] nhãn vi → đoán en: mutiple 1c 2c 3a 4a 5D 6b 7c 8d 9B 10b
- [validation/vie_sms_dev] nhãn vi → đoán en: 2patent 3copyright
- [validation/vie_sms_dev] nhãn vi → đoán en: 1 Personnel 2 programming 3 application form 4 - 2 hours
- [validation/vie_sms_dev] nhãn vi → đoán en: The VCB MasterCard 526418...922 su dung tai AmazonPrime Membership amzn.com/prme NV so tien 01 USD
- [validation/vie_sms_dev] nhãn vi → đoán en: Merci
- [validation/vie_sms_dev] nhãn vi → đoán en: F
- [validation/vie_sms_dev] nhãn vi → đoán en: Your Steam code for confirming your phone is 12683
- [validation/vie_sms_dev] nhãn vi → đoán en: But I feel like drinking beer
- [validation/vie_sms_dev] nhãn vi → đoán en: Kill her
- [validation/vie_sms_dev] nhãn vi → đoán en: Thank you very much :) and good night!
- [validation/vie_sms_dev] nhãn vi → đoán en: Your Steam code for confirming your phone number is 37884
- [test/sms_phishing] nhãn en → đoán vi: Okie
- [test/imc25] nhãn en → đoán vi: hi <URL>
- [test/imc25] nhãn en → đoán vi: Hi
- [test/imc25] nhãn en → đoán vi: VOTE Nengi
- [test/spamscam_test] nhãn vi → đoán en: Your Firebase App verification code is [NUMBER]
- [test/spamscam_test] nhãn vi → đoán en: Telegram code: [NUMBER] You can also tap on this link to log in: https://t.me/login/[NUMBER]
- [test/spamscam_test] nhãn vi → đoán en: Telegram code [NUMBER]
- [test/spamscam_test] nhãn vi → đoán en: <#> Ma OTP BE GROUP cua ban la 6598 Oye0OKTj+Xw
- [test/spamscam_test] nhãn vi → đoán en: [NUMBER] is your Grab Activation Code (GAC). It expires in 2 minutes. Do not share it with anyone.
- [test/spamscam_test] nhãn vi → đoán en: Your Pizza Hut verification code is [NUMBER]
- [test/spamscam_test] nhãn vi → đoán en: M xc nhn Twitter ca bn l [NUMBER]
