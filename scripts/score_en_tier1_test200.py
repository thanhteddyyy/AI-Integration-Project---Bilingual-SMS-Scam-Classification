"""Score the saved tier-1 predictions on 200 random English test messages, with old vs reviewed labels.

No model is trained. A non-empty `user_label` (legitimate / spam / scam / exclude) overrides the AI `review_label`.
Usage:  py -3.11 scripts/score_en_tier1_test200.py            (add --check to only validate the files)
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import f1_score, fbeta_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "tier1" / "en_test200_review.csv"
LABELS = ["legitimate", "spam", "scam"]

review = pd.read_csv(ROOT / "data/review/en_tier1_test200_ai.csv", encoding="utf-8-sig", keep_default_na=False)
user = review["user_label"].str.strip()
review["new"] = user.where(user.ne(""), review["review_label"])
if bad := set(review["new"]) - set(LABELS) - {"exclude"}:
    raise SystemExit(f"invalid labels: {bad}")

rows = []
for model in ("naive_bayes", "svm", "charcnn"):
    preds = pd.read_csv(ROOT / f"artifacts/bilingual/{model}/predictions_test.csv", low_memory=False)
    d = review.merge(preds[["sample_id", "label_level_1", "prediction"]], on="sample_id", how="left", validate="1:1")
    assert d["prediction"].notna().all(), f"{model}: missing predictions"
    kept = d[d["new"].ne("exclude")]
    sure = kept[kept["certainty"].eq("sure") | kept["user_label"].str.strip().ne("")]
    for name, part, col in [("old labels, all 200", d, "label_level_1"), ("old labels, kept rows", kept, "label_level_1"),
                            ("new labels, kept rows", kept, "new"),
                            ("old labels, sure rows", sure, "label_level_1"), ("new labels, sure rows", sure, "new")]:
        y, p = part[col].eq("scam"), part["prediction"].eq("scam")
        rows.append({"labels": name, "model": model, "n": len(part), "n_scam": int(y.sum()),
                     "precision": precision_score(y, p), "recall": recall_score(y, p), "f2": fbeta_score(y, p, beta=2),
                     "false_alarm": (p & ~y).sum() / (~y).sum(),
                     "macro_f1": f1_score(part[col], part["prediction"], labels=LABELS, average="macro")})
if "--check" in sys.argv:
    print("OK", len(rows), "result rows")
else:
    table = pd.DataFrame(rows)
    for c in ("precision", "recall", "f2", "false_alarm", "macro_f1"):
        table[c] = (100 * table[c]).round(1)
    table.to_csv(OUT, index=False)
    print(table.sort_values(["labels", "model"]).to_string(index=False))
    print("saved:", OUT)
