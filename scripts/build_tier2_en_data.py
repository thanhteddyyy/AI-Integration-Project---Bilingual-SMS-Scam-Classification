"""Build the frozen English tier-2 data set (6 classes, plan 29/11 + review 30/11). Run locally, then upload.

Input
  data/processed/modeling_data.csv          English pipeline output (IMC25 scam_type after the adapter)
  data/review/en_tier2_review_v1.csv        human review of 150 IMC25 test rows + 163 SmishX scams (30/11)

Output  data/processed_tier2_en/
  tier2_en_data.csv     one row per message, column `split`:
                          pool          IMC25 train+validation split of tier 1 (labels = IMC25 + rule fix) -> train / CV
                          noisy_test    IMC25 test split minus the reviewed rows (labels = IMC25 + rule fix) -> report only
                          gold_test     reviewed IMC25 test rows still scam (labels = human)
                          external_test reviewed SmishX rows still scam (labels = human)
  rule_fix_check.csv    on gold rows: IMC25 label, rule label, human label -> how good is the rule fix?
  build_summary.json    counts

Rule fix ("sửa lỗi có quy luật bằng luật", plan 29/11): a row IMC25 labels other_scam whose text matches a keyword
rule for prize / gov_utility (scam_baseline.data.en_scam_rules) gets that class. Only
other_scam is touched: the review showed it is the bucket that hides the other scenarios (Tata Safari prizes,
toll invoices, electricity cut-offs ...); the bank rule is too broad ("payment") to be used as a fix.

No template leak: tier 1 already split IMC25 by template family, gold rows come from the test split, and no SmishX
family occurs in IMC25 (checked 30/11). The script asserts both.

Usage:  PYTHONPATH=src py -3.11 scripts/build_tier2_en_data.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scam_baseline.data.en_scam_rules import suggest  # noqa: E402
from scam_baseline.data.scam_types import EN_TIER2_CLASSES, merge_en_scam_type  # noqa: E402

# Spot check 30/11 on the training pool: gov (electricity cut-off, stimulus check, toll) and prize (Tata Safari,
# Flipkart lucky draw) fixes are almost all right; delivery ("Applicant Tracking System", "OTA package") and social
# ("Dear Sir/Mam", "Can you transfer") fixes are mostly wrong -> only these two targets.
FIX_TARGETS = {"prize_lottery", "gov_utility_services"}


def reviewed_rows(review: pd.DataFrame, role: str) -> pd.DataFrame:
    part = review[(review["role"] == role) & (review["review_label"].str.strip() == "")].copy()
    part["human"] = part["review_scam_type"].where(part["review_scam_type"].str.strip() != "", part["suggested_scam_type"])
    bad = set(part["human"]) - set(EN_TIER2_CLASSES)
    if bad:
        raise SystemExit(f"{role}: classes outside the English tier-2 list: {bad}")
    return part


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/modeling_data.csv")
    ap.add_argument("--review", default="data/review/en_tier2_review_v1.csv")
    ap.add_argument("--out-dir", default="data/processed_tier2_en")
    ap.add_argument("--no-rule-fix", action="store_true")
    args = ap.parse_args()

    df = pd.read_csv(ROOT / args.data, low_memory=False)
    review = pd.read_csv(ROOT / args.review, keep_default_na=False, dtype=str)
    scam = df[df["label_level_1"] == "scam"]

    imc = scam[scam["source_dataset"] == "imc25"].copy()
    imc["imc_scam_type"] = imc["scam_type"].map(merge_en_scam_type)
    bad = set(imc["imc_scam_type"]) - set(EN_TIER2_CLASSES)
    if bad:
        raise SystemExit(f"IMC25 scam_type outside the English tier-2 classes: {bad}")
    rule = imc["text_raw"].astype(str).map(lambda t: suggest(t)[0])
    fix = (~args.no_rule_fix) & imc["imc_scam_type"].eq("other_scam") & rule.isin(FIX_TARGETS)
    imc["rule_scam_type"] = rule
    imc["rule_fixed"] = fix
    imc["label_level_1"] = imc["imc_scam_type"].where(~fix, rule)

    reviewed_imc = set(review.loc[review["role"] == "gold_test", "sample_id"])
    gold = reviewed_rows(review, "gold_test")
    ext = reviewed_rows(review, "external")

    imc["split"] = "pool"
    imc.loc[imc["split"].eq("pool") & (df.loc[imc.index, "split"] == "test"), "split"] = "noisy_test"
    imc = imc[~imc["sample_id"].isin(reviewed_imc)]  # the 150 reviewed rows only appear as gold_test

    gold_rows = scam.set_index("sample_id").loc[gold["sample_id"]].reset_index()
    gold_rows["imc_scam_type"] = gold_rows["scam_type"].map(merge_en_scam_type)
    gold_rows["rule_scam_type"] = gold_rows["text_raw"].astype(str).map(lambda t: suggest(t)[0])
    gold_rows["rule_fixed"] = False
    gold_rows["label_level_1"] = gold.set_index("sample_id").loc[gold_rows["sample_id"], "human"].values
    gold_rows["split"] = "gold_test"

    ext_rows = scam.set_index("sample_id").loc[ext["sample_id"]].reset_index()
    ext_rows["imc_scam_type"] = ""
    ext_rows["rule_scam_type"] = ext_rows["text_raw"].astype(str).map(lambda t: suggest(t)[0])
    ext_rows["rule_fixed"] = False
    ext_rows["label_level_1"] = ext.set_index("sample_id").loc[ext_rows["sample_id"], "human"].values
    ext_rows["split"] = "external_test"

    # template leaks
    pool_fams = set(imc.loc[imc["split"] == "pool", "family_id"])
    for name, part in (("gold_test", gold_rows), ("external_test", ext_rows), ("noisy_test", imc[imc["split"] == "noisy_test"])):
        leak = part["family_id"].isin(pool_fams).sum()
        if leak:
            raise SystemExit(f"{name}: {leak} rows share a template family with the training pool")

    cols = ["sample_id", "source_dataset", "source_record_id", "language", "text_raw", "text_clean",
            "imc_scam_type", "rule_scam_type", "rule_fixed", "label_level_1", "family_id", "split"]
    out = pd.concat([imc[cols], gold_rows[cols], ext_rows[cols]], ignore_index=True)
    out = out.rename(columns={"family_id": "group_id"})
    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_dir / "tier2_en_data.csv", index=False, encoding="utf-8-sig")

    # how good are IMC25 labels and the rule fix, measured on the human gold rows
    g = gold_rows.copy()
    g["fixed_label"] = g["imc_scam_type"].where(~(g["imc_scam_type"].eq("other_scam") & g["rule_scam_type"].isin(FIX_TARGETS)),
                                                g["rule_scam_type"])
    g[["sample_id", "text_raw", "imc_scam_type", "rule_scam_type", "fixed_label", "label_level_1"]].rename(
        columns={"label_level_1": "human_label"}).to_csv(out_dir / "rule_fix_check.csv", index=False, encoding="utf-8-sig")
    touched = g["fixed_label"].ne(g["imc_scam_type"])
    n_reviewed = int((review["role"] == "gold_test").sum())
    summary = {
        "classes": EN_TIER2_CLASSES,
        "rows_by_split": out["split"].value_counts().to_dict(),
        "class_by_split": {s: p["label_level_1"].value_counts().to_dict() for s, p in out.groupby("split")},
        "families_by_split": out.groupby("split")["group_id"].nunique().to_dict(),
        "rule_fixed_rows": {s: int(p["rule_fixed"].sum()) for s, p in out.groupby("split")},
        "imc25_review": {
            "reviewed_rows": n_reviewed,
            "still_scam": int(len(gold_rows)),
            "not_scam_or_unusable": n_reviewed - int(len(gold_rows)),
            "imc_label_accuracy_on_scam": float((g["imc_scam_type"] == g["label_level_1"]).mean()),
            "fixed_label_accuracy_on_scam": float((g["fixed_label"] == g["label_level_1"]).mean()),
            "rule_fix_rows_on_gold": int(touched.sum()),
            "rule_fix_correct_on_gold": int((touched & g["fixed_label"].eq(g["label_level_1"])).sum()),
        },
        "smishx_review": {"reviewed_rows": int((review["role"] == "external").sum()), "still_scam": int(len(ext_rows))},
    }
    (out_dir / "build_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
