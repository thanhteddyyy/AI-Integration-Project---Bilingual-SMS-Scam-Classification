"""Prepare the Colab run of English tier 2: writes the notebook AND the zip to upload.

  notebooks/colab_tier2_en.ipynb   GPU check -> upload zip -> install -> data check -> train NB/SVM/CharCNN with 5-fold
                                   grouped CV -> show report -> download colab_tier2_en_results.zip
  tier2-en-colab.zip (repo root, ignored by git): code + configs + data/processed_tier2_en + tier-1 SVM (for the
                                   chain tier 1 -> tier 2 on SmishX)

Build the data first:  PYTHONPATH=src py -3.11 scripts/build_tier2_en_data.py
Then:                  py -3.11 scripts/prepare_colab_tier2_en.py
After Colab: unzip colab_tier2_en_results.zip at the repo root (it holds reports/tier2_en/ and artifacts/tier2_en/).
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "colab_tier2_en.ipynb"
ZIP = ROOT / "tier2-en-colab.zip"
PREFIX = "bilingual-scam-baseline"  # folder name inside the zip (same as the other Colab zip)
SKLEARN_VERSION = "1.9.1"  # = local + demo bundle; joblib models only load with the same version

CODE_DIRS = ["src", "scripts", "configs"]
ROOT_FILES = ["pyproject.toml", "requirements.txt", "README.md"]
DATA_FILES = [
    "data/processed_tier2_en/tier2_en_data.csv",
    "data/processed_tier2_en/build_summary.json",
    "data/processed_tier2_en/rule_fix_check.csv",
    "artifacts/bilingual/svm/model.joblib",  # tier 1, only for the chain evaluation
]


def build_zip() -> dict:
    missing = [f for f in DATA_FILES if not (ROOT / f).exists()]
    if missing:
        raise SystemExit(f"missing files (run scripts/build_tier2_en_data.py first): {missing}")
    n = 0
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ROOT_FILES:
            if (ROOT / name).exists():
                z.write(ROOT / name, f"{PREFIX}/{name}")
                n += 1
        for d in CODE_DIRS:
            for path in (ROOT / d).rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                    z.write(path, f"{PREFIX}/{path.relative_to(ROOT).as_posix()}")
                    n += 1
        for name in DATA_FILES:
            z.write(ROOT / name, f"{PREFIX}/{name}")
            n += 1
    print(f"wrote {ZIP} ({n} files, {ZIP.stat().st_size / 1e6:.1f} MB)")
    return pd.read_csv(ROOT / DATA_FILES[0], usecols=["split"])["split"].value_counts().to_dict()


cells: list[tuple[str, str]] = []


def md(text: str) -> None:
    cells.append(("markdown", text.strip("\n")))


def code(text: str) -> None:
    cells.append(("code", text.strip("\n")))


def build_notebook(expected: dict) -> None:
    md("""
# Tầng 2 tiếng Anh – train và chấm trên Google Colab

6 loại lừa đảo: `banking_finance`, `gov_utility_services`, `delivery_logistics`, `prize_lottery`, `social_impersonation`, `other_scam`.
So sánh **Naive Bayes, Linear SVM, CharCNN**; chọn theo **macro-F1 trung bình CV 5 lượt chia theo khuôn** (giống tầng 2 tiếng Việt).

| Tập | Nguồn | Vai trò |
|---|---|---|
| train / validation | IMC25 (nhãn IMC25 + sửa bằng luật, có nhiễu) | train, CV để chọn model |
| **gold_test** | 110 tin IMC25 do người rà 30/11 | test chính |
| **external_test** | 142 tin SmishX do người rà | tin thật từ nguồn khác + chuỗi tầng 1 → tầng 2 |
| noisy_test | phần còn lại của test IMC25 (nhãn IMC25) | chỉ để so sánh |

**Chuẩn bị:** `Runtime → Change runtime type → T4 GPU`, kéo thả `tier2-en-colab.zip` vào thanh 📁 Files, rồi `Runtime → Run all`.
Thời gian khoảng **15–30 phút** với GPU (CharCNN × 5 lượt CV chiếm phần lớn; NB/SVM vài phút).

**Kết thúc:** tải về `colab_tier2_en_results.zip`, giải nén ở thư mục gốc repo trên máy (ra `reports/tier2_en/` và `artifacts/tier2_en/`).
""")
    md("## Bước 1 – Kiểm tra GPU")
    code("""
import torch
print("PyTorch:", torch.__version__)
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "KHÔNG CÓ – CharCNN sẽ rất chậm (bật GPU hoặc bỏ CharCNN ở bước 5)")
""")
    md("## Bước 2 – Tải mã nguồn + dữ liệu (`tier2-en-colab.zip`)\nNếu chưa kéo thả file zip vào thanh 📁 Files, ô dưới sẽ hiện nút **Choose Files**.")
    code(f"""
import glob, os, zipfile
from google.colab import files

ZIP_NAME = "tier2-en-colab.zip"
WORK = "/content"
PROJECT = f"{{WORK}}/{PREFIX}"
if not os.path.exists(PROJECT):
    local = f"{{WORK}}/{{ZIP_NAME}}"
    if not os.path.exists(local):
        print("Chọn file", ZIP_NAME)
        local = f"{{WORK}}/" + next(iter(files.upload()))
    zipfile.ZipFile(local).extractall(WORK)
os.chdir(PROJECT)
print("Thư mục làm việc:", os.getcwd())
""")
    md(f"## Bước 3 – Cài thư viện\n`scikit-learn` ghim bản **{SKLEARN_VERSION}** (giống máy local và gói demo) để model SVM tải về máy dùng được.")
    code(f"""
!pip install -q -e .
import subprocess, sys
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "scikit-learn=={SKLEARN_VERSION}"], capture_output=True, text=True)
print("Ghim scikit-learn {SKLEARN_VERSION}:", "OK" if r.returncode == 0 else "KHÔNG ĐƯỢC – model chỉ dùng được trên Colab\\n" + r.stderr[-400:])
SRC = os.path.join(PROJECT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
os.environ["PYTHONPATH"] = SRC + os.pathsep + os.environ.get("PYTHONPATH", "")
import sklearn, scam_baseline
print("scikit-learn", sklearn.__version__, "| scam_baseline OK")
""")
    md("## Bước 4 – Kiểm tra dữ liệu đúng bản đã chốt\nMọi dòng phải ghi **khớp**; nếu **KHÁC** → zip cũ, chạy lại `scripts/prepare_colab_tier2_en.py` trên máy.")
    code(f"""
import json
import pandas as pd
EXPECTED = {expected!r}
data = pd.read_csv("data/processed_tier2_en/tier2_en_data.csv", encoding="utf-8-sig")
counts = data["split"].value_counts().to_dict()
for split, n in EXPECTED.items():
    print(f"{{split:14s}} {{counts.get(split)}}  {{'khớp' if counts.get(split) == n else 'KHÁC (mong đợi %d)' % n}}")
print("Tầng 1 (cho chuỗi):", "có" if os.path.exists("artifacts/bilingual/svm/model.joblib") else "THIẾU")
display(pd.crosstab(data["label_level_1"], data["split"]))
print(json.dumps(json.load(open("data/processed_tier2_en/build_summary.json", encoding="utf-8"))["imc25_review"], indent=1))
""")
    md("""
## Bước 5 – Train + chấm tầng 2 tiếng Anh
Mặc định chạy cả 3 model. Không có GPU thì sửa thành `--models nb svm`.
Kết quả cuối: model được chọn train lại trên toàn bộ dữ liệu → `artifacts/tier2_en/final/model.joblib` (dùng cho `predict_pipeline`).
""")
    code("""
!python scripts/train_tier2_en.py --models nb svm charcnn --cv-folds 5
""")
    md("## Bước 6 – Xem báo cáo")
    code("""
from IPython.display import Markdown
display(Markdown(open("reports/tier2_en/summary.md", encoding="utf-8").read()))
""")
    md("## Bước 7 – Thử vài tin tiếng Anh với model cuối")
    code("""
import joblib
from scam_baseline.data.clean import clean_text
from scam_baseline.data.adapters import normalize_en_placeholders
final = joblib.load("artifacts/tier2_en/final/model.joblib")
samples = [
    "USPS: your package could not be delivered due to an incomplete address. Update here: usps-redeliver.top",
    "Wells Fargo: your account has been locked due to unusual activity. Verify now: wf-secure-login.com",
    "Hi Mum, I dropped my phone, this is my new number. Can you send me $300 for a new one?",
    "Congratulations! You have won a $1000 Walmart gift card. Claim your prize: walmart-win.top",
    "IRS: You are eligible for a tax refund of $812. Submit your details at irs-refund-gov.info",
    "Netflix: your payment failed, update your billing info to keep watching: netflix-billing.co",
]
for s in samples:
    print(f"{final.predict([normalize_en_placeholders(clean_text(s))])[0]:22s} | {s[:90]}")
""")
    md("## Bước 8 – Đóng gói kết quả để tải về")
    code("""
OUT = f"{WORK}/colab_tier2_en_results.zip"
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for top in ["artifacts/tier2_en", "reports/tier2_en"]:
        for path in glob.glob(f"{top}/**/*", recursive=True):
            if os.path.isfile(path) and "_cv_charcnn" not in path:  # bỏ model tạm của từng lượt CV
                z.write(path)
print(OUT, f"{os.path.getsize(OUT) / 1e6:.1f} MB | scikit-learn {sklearn.__version__}")
print("Nếu trình duyệt không tự tải: thanh 📁 Files → chuột phải colab_tier2_en_results.zip → Download")
files.download(OUT)
""")

    def to_source(text: str) -> list[str]:
        lines = text.split("\n")
        return [line + "\n" for line in lines[:-1]] + [lines[-1]]

    nb = {
        "cells": [
            ({"cell_type": "markdown", "metadata": {}, "source": to_source(src)} if kind == "markdown" else
             {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_source(src)})
            for kind, src in cells
        ],
        "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                     "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5,
    }
    NOTEBOOK.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {NOTEBOOK} ({len(cells)} cells)")


if __name__ == "__main__":
    build_notebook(build_zip())
