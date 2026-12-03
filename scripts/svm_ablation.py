"""Does the SVM need word pieces, character pieces, or both? (explanation only: the chosen models do not change)

Same data, same settings; only the kind of text pieces changes. NB (words only, as in the project) is the reference.
  tier 1     train on train, score on validation (F2 of scam, macro-F1 of the 3 classes)
  tier 2     5-fold CV by template family on train + validation (macro-F1), as used to select the model
No saved model or official report is touched. Output: reports/ablation/svm_word_char.csv

Usage:  py -3.11 scripts/svm_ablation.py            (--check = quick run on little data, prints no scores)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, fbeta_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import FeatureUnion

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from scam_baseline.models.classical import build_naive_bayes, build_svm  # noqa: E402

CHECK = "--check" in sys.argv
VARIANTS = ["NB (words)", "SVM words only", "SVM characters only", "SVM words + characters"]
OFFICIAL = {("tier 1 val", "NB (words)"): 92.3, ("tier 1 val", "SVM words + characters"): 93.6,
            ("tier 2 VI CV", "NB (words)"): 70.2, ("tier 2 VI CV", "SVM words + characters"): 79.5,
            ("tier 2 EN CV", "NB (words)"): 75.8, ("tier 2 EN CV", "SVM words + characters"): 82.0}


def config(name):
    return yaml.safe_load((ROOT / "configs" / name).read_text(encoding="utf-8"))


def build(variant, cfg):
    if variant.startswith("NB"):
        return build_naive_bayes(cfg)
    model = build_svm(cfg)
    keep = {"SVM words only": ["word_tfidf"], "SVM characters only": ["char_tfidf"]}.get(variant)
    if keep:
        parts = [p for p in model.named_steps["features"].transformer_list if p[0] in keep]
        model.set_params(features=FeatureUnion(parts))
    return model


def read(path):
    d = pd.read_csv(ROOT / path, encoding="utf-8-sig", low_memory=False, keep_default_na=False)
    d["text_clean"] = d["text_clean"].astype(str)
    return d


def main():
    rows = []

    cfg = config("bilingual.yaml")
    data = read("data/processed_bilingual/modeling_data.csv")
    train, val = data[data["split"].eq("train")], data[data["split"].eq("validation")]
    if CHECK:
        train, val = train.sample(800, random_state=0), val.sample(200, random_state=0)
    for v in VARIANTS:
        print("tier 1:", v, flush=True)
        t = time.time()
        model = build(v, cfg).fit(train["text_clean"], train["label_level_1"])
        pred = pd.Series(model.predict(val["text_clean"]), index=val.index)

        def f2(mask):
            return 100 * fbeta_score(val[mask]["label_level_1"].eq("scam"), pred[mask].eq("scam"), beta=2, zero_division=0)
        everything = pd.Series(True, index=val.index)
        not_scam = val["label_level_1"].ne("scam")
        rows.append({"part": "tier 1 val", "variant": v, "main_score": f2(everything),
                     "F2_vi": f2(val["language"].eq("vi")), "F2_en": f2(val["language"].eq("en")),
                     "macro_f1": 100 * f1_score(val["label_level_1"], pred, average="macro"),
                     "false_alarm": 100 * (pred.eq("scam") & not_scam).sum() / not_scam.sum(),
                     "seconds": time.time() - t})

    vi = read("data/processed_tier2_vi/tier2_data.csv")
    en = read("data/processed_tier2_en/tier2_en_data.csv")
    for part, cfg, dev in [
        ("tier 2 VI CV", config("tier2_vietnamese.yaml"), vi[vi["split"].isin(["train", "validation"])]),
        ("tier 2 EN CV", config("tier2_english.yaml"), en[en["split"].eq("pool")]),
    ]:
        dev = dev.reset_index(drop=True)
        folds = 5
        if CHECK:
            dev, folds = dev.sample(min(len(dev), 400), random_state=0).reset_index(drop=True), 2
        cv = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=int(cfg["seed"]))
        splits = list(cv.split(dev["text_clean"], dev["label_level_1"], dev["group_id"]))
        for v in VARIANTS:
            print(f"{part}: {v}", flush=True)
            t = time.time()
            scores = []
            for tr, te in splits:
                model = build(v, cfg).fit(dev.loc[tr, "text_clean"], dev.loc[tr, "label_level_1"])
                scores.append(100 * f1_score(dev.loc[te, "label_level_1"], model.predict(dev.loc[te, "text_clean"]),
                                             labels=cfg["data"]["class_order"], average="macro", zero_division=0))
            rows.append({"part": part, "variant": v, "main_score": np.mean(scores), "plus_minus": np.std(scores),
                         "seconds": time.time() - t})

    if CHECK:
        print("CHECK OK:", len(rows), "rows (scores not shown)")
        return
    table = pd.DataFrame(rows)
    table["official"] = [OFFICIAL.get((p, v)) for p, v in zip(table["part"], table["variant"])]
    table = table.round(1)
    out = ROOT / "reports" / "ablation" / "svm_word_char.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False)
    first = ["part", "variant", "main_score", "plus_minus", "official"]
    print("\nMain result (tier 1 = F2 scam, tier 2 = macro-F1)")
    print(table[first].to_string(index=False, na_rep="-"))
    print("\nTier 1 details")
    print(table[table["part"].eq("tier 1 val")][["variant", "F2_vi", "F2_en", "macro_f1", "false_alarm"]].to_string(index=False))
    off = table.dropna(subset=["official"])
    bad = off[(off["main_score"] - off["official"]).abs() > 0.15]
    print("\nMatches the official numbers:", "YES" if bad.empty else "NO - check: " + "; ".join(bad["part"] + " / " + bad["variant"]))
    print("Saved:", out)


if __name__ == "__main__":
    main()
