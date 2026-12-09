# Raw data (`data/raw/`)

Pipeline không ghi đè các file dữ liệu nguồn gốc. Quy tắc gán nhãn chuẩn lưu ở [`definition_of_ham_spam_scam.md`](../../definition_of_ham_spam_scam.md) và toàn bộ quyết định sửa nhãn nằm ở `data/review/`.

## 1. Nguồn tiếng Anh

| File | Nguồn | Vai trò |
|---|---|---|
| `final_dataset_output.csv` | **IMC25** (Fishing for Smishing) | Tập chính tiếng Anh (chủ yếu tin scam; cũng dùng cho tầng 2 EN) |
| `Dataset_5971.csv` | **SMS Phishing Dataset** | Bổ sung tin bình thường (`legitimate`) và `spam` tiếng Anh |
| `dataset.csv` | **SmishX** | **Chỉ dùng để chấm (external)** cho tầng 1 và tầng 2 EN, không train |

## 2. Nguồn tiếng Việt (chuẩn v3 đang dùng)

| File | Nguồn | Vai trò |
|---|---|---|
| `full_dataset_spamscam.csv`, `train_dataset_spamscam.csv`, `test_dataset_spamscam.csv` | **SpamScam** (tập gốc của Tuấn) | Đầu vào gốc cho `scripts/apply_vi_labels_v3.py` và `scripts/build_vi_crawl_external.py` |
| `train_dataset_spamscam_v3.csv`, `test_dataset_spamscam_v3.csv` | **SpamScam (nhãn v3 đã rà tay)** | Tập chính tiếng Việt cho tầng 1 và nguồn chính cho tầng 2 VI |
| `corpus_dataset_vie-spam-sms-filtering.txt` | **vie-spam-sms** (2015, bản gốc) | Nguồn gốc tin SMS thật tiếng Việt |
| `vie_sms_corpus_v3.csv`, `vie_sms_corpus_dev_v3.csv`, `vie_sms_corpus_holdout_v3.csv` | **vie-spam-sms (bản v3 đã tách)** | `dev` đưa vào train (chữa lối tắt "có dấu = scam"); `holdout` khóa làm external |

## 3. Tin lừa đảo tiếng Việt thật (crawl báo chí, người duyệt 100%)

| File | Vai trò |
|---|---|
| `vi_crawl_external.csv` | Tập sạch đợt 1–2 (22 SMS khuôn mới + 2 ham) đưa vào external tầng 1 |
| `vi_crawl_external_full.csv` | Tập đầy đủ đợt 1–2 (44 scam mọi kênh + 4 ham) chấm ngoài pipeline (`scripts/score_vi_crawl_full.py`) |
| `vi_crawl_tier2_train.csv` | Tin crawl đợt 1–2 bổ sung vào tập train tầng 2 VI (`scripts/train_tier2.py`) |
| `vi_crawl_tier2_external.csv` | Tin crawl đợt 3 (9 tin scam thật) làm tập external cho tầng 2 VI |

## 4. File lịch sử / không còn đưa vào pipeline

- `vietnamese_spamscam_reannotated.csv`, `train_dataset_spamscam_reannotated.csv`, `test_dataset_spamscam_reannotated.csv`: nhãn tách bằng từ khóa cũ trước bản v3 (chỉ giữ để đối chiếu).
- `vi_dataset_vnese_spam_post_in_social.csv`: đã loại khỏi pipeline vì chứa bản dịch máy từ UCI gây rò rỉ chéo ngôn ngữ (`docs/NHAT_KY_THAY_DOI_DU_LIEU.md`).
