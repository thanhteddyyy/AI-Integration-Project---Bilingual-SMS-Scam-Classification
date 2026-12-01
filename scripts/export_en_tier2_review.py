"""Export the English tier-2 review file (plan 29/11, docs/TONG_KET_TIEN_DO.md section 3.1b, step 1).

Rows:
  * ~150 IMC25 scam messages from the TEST split, one per family, the same number per class
    -> after review: gold test + estimate of how often IMC25 scam_type is wrong
  * every SmishX scam message (163) -> after review: real-world external set

Each row gets a suggested class from keyword rules ("impersonated entity first", same as Vietnamese).
For IMC25 the rule is compared with the dataset's own label; disagreements are flagged.

Usage:  PYTHONPATH=src py -3.11 scripts/export_en_tier2_review.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

EN_TIER2_CLASSES = [
    "banking_finance",
    "gov_utility_services",
    "delivery_logistics",
    "prize_lottery",
    "social_impersonation",
    "other_scam",
]

# IMC25 scam_type after the adapter -> English tier-2 class (government + telecom merged, as in Vietnamese)
EN_MERGE = {"government_services": "gov_utility_services", "telecom_account": "gov_utility_services"}

from scam_baseline.data.en_scam_rules import suggest  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/modeling_data.csv")
    ap.add_argument("--out", default="data/review/en_tier2_review_v1.csv")
    ap.add_argument("--per-class", type=int, default=25)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    scam = df[df["label_level_1"] == "scam"].copy()
    scam["imc_scam_type"] = scam["scam_type"].map(lambda v: EN_MERGE.get(v, v))

    # ---- IMC25: test split, one message per family, equal count per class --------------------
    imc = scam[(scam["source_dataset"] == "imc25") & (scam["split"] == "test")]
    imc = imc[imc["imc_scam_type"].isin(EN_TIER2_CLASSES)]
    one_per_family = imc.sample(frac=1, random_state=args.seed).drop_duplicates("family_id")
    picks = []
    for cls in EN_TIER2_CLASSES:
        pool = one_per_family[one_per_family["imc_scam_type"] == cls]
        picks.append(pool.head(args.per_class))
    imc_pick = pd.concat(picks)
    # classes with fewer families than --per-class: top up from the largest classes so the total stays 6 * per_class
    short = len(EN_TIER2_CLASSES) * args.per_class - len(imc_pick)
    if short > 0:
        rest = one_per_family.drop(imc_pick.index)
        big = rest["imc_scam_type"].value_counts().index.tolist()
        extra = pd.concat([rest[rest["imc_scam_type"] == c] for c in big]).head(0)
        i = 0
        while len(extra) < short:
            c = big[i % len(big)]
            cand = rest[(rest["imc_scam_type"] == c) & ~rest.index.isin(extra.index)].head(1)
            if not cand.empty:
                extra = pd.concat([extra, cand])
            i += 1
        imc_pick = pd.concat([imc_pick, extra])

    # ---- SmishX: all scam rows -------------------------------------------------------------------
    smx = scam[scam["source_dataset"] == "smishx"].copy()
    smx["imc_scam_type"] = ""

    out = pd.concat([imc_pick, smx])
    sug = out["text_raw"].astype(str).map(suggest)
    out["rule_scam_type"] = [s[0] for s in sug]
    out["suggest_rule"] = [s[1] for s in sug]

    def final(row) -> tuple[str, str]:
        rule, imc_lab = row["rule_scam_type"], row["imc_scam_type"]
        if row["source_dataset"] == "imc25":
            if not rule or rule == imc_lab:
                return imc_lab, ""
            return rule, f"CHECK: IMC25 says {imc_lab}, rule says {rule}"
        if not rule:
            return "other_scam", "CHECK: no rule matched"
        return rule, ""

    fin = out.apply(final, axis=1)
    out["suggested_scam_type"] = [f[0] for f in fin]
    out["flag"] = [f[1] for f in fin]
    out["role"] = out["source_dataset"].map({"imc25": "gold_test", "smishx": "external"})
    out["review_label"] = ""
    out["review_scam_type"] = ""
    out["review_note"] = ""

    out["_cls"] = out["suggested_scam_type"].map(EN_TIER2_CLASSES.index)
    out = out.sort_values(["role", "_cls", "flag"], ascending=[False, True, False]).reset_index(drop=True)
    out.insert(0, "review_id", [f"EN2_{i + 1:03d}" for i in range(len(out))])
    cols = [
        "review_id", "role", "source_dataset", "sample_id", "source_record_id", "family_id", "text_raw",
        "imc_scam_type", "suggested_scam_type", "suggest_rule", "flag",
        "review_label", "review_scam_type", "review_note",
    ]
    out = out[cols].rename(columns={"text_raw": "text"})
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False, encoding="utf-8-sig")

    print(f"wrote {args.out}: {len(out)} rows")
    print(out.groupby(["role", "suggested_scam_type"]).size().to_string())
    imc_rows = out[out["role"] == "gold_test"]
    print("IMC25 picks by IMC label:\n" + imc_rows["imc_scam_type"].value_counts().to_string())
    print(f"IMC25 rows where rule disagrees with IMC label: {(imc_rows['flag'] != '').sum()}")
    print(f"SmishX rows with no rule match: {(out[out['role'] == 'external']['flag'] != '').sum()}")


if __name__ == "__main__":
    main()
