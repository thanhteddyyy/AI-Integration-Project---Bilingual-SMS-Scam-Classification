"""Train and evaluate English tier 2 (6 scam types) with NB, SVM and CharCNN. Made to run on Colab
(notebooks/colab_tier2_en.ipynb), works locally too.

Data: data/processed_tier2_en/tier2_en_data.csv (scripts/build_tier2_en_data.py, frozen 30/11)
  pool           IMC25 rows of the tier-1 train+validation split, IMC25 labels + rule fix (noisy)  -> train / CV
  gold_test      110 IMC25 test rows reviewed by a human (30/11)                                    -> main test
  external_test  142 SmishX scams reviewed by a human: another source, never seen in training        -> real-world test
  noisy_test     the other IMC25 test rows with IMC25 labels (+ rule fix)                            -> report only

Selection rule (same as Vietnamese tier 2, decision 2026-11-27): highest mean macro-F1 of 5-fold grouped CV on the
pool (families never cross folds); a gap smaller than one std counts as a tie -> prefer the simpler model.
Gold / SmishX / noisy test and the chain tier 1 -> tier 2 are reported, never used to select.

Outputs: reports/tier2_en/summary.md (+ comparison.csv, per_class.csv, metrics_tier2_en.json, predictions.csv,
top_features_<model>.csv), artifacts/tier2_en/<model>/, artifacts/tier2_en/final/model.joblib (selected model
retrained on every reviewed / labelled row, for predict_pipeline).

Usage (repository root):
  PYTHONPATH=src python scripts/train_tier2_en.py                  # NB + SVM + CharCNN
  PYTHONPATH=src python scripts/train_tier2_en.py --models nb svm  # skip CharCNN (no GPU)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from scam_baseline.data.scam_types import EN_TIER2_CLASSES, EN_TIER2_GROUPS  # noqa: E402
from scam_baseline.io_utils import ensure_dir, set_global_seed, write_json  # noqa: E402
from scam_baseline.models.classical import build_naive_bayes, build_svm, train_classical_model  # noqa: E402
from scam_baseline.tier2 import assign_family_splits, tier2_metrics, top_features  # noqa: E402
from train_tier2 import fmt, grouped_cv  # noqa: E402  (same CV as Vietnamese tier 2)

MODEL_ALIASES = {"nb": "naive_bayes", "naive_bayes": "naive_bayes", "svm": "svm", "charcnn": "charcnn"}
EVAL_SETS = {"gold_test": "test", "external_test": "external_test"}  # our split name -> trainer split name


def load_en_config(path: str | Path) -> dict:
    """Like scam_baseline.config.load_config, without the tier-1 checks (no raw sources here)."""
    path = Path(path).resolve()
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    config["_config_path"] = str(path)
    config["_project_root"] = str(ROOT)
    config["paths"] = {k: str((ROOT / v).resolve()) if not Path(v).is_absolute() else v for k, v in config["paths"].items()}
    return config


def metrics(truth, pred, class_order) -> dict:
    return tier2_metrics(list(truth), list(pred), class_order, EN_TIER2_GROUPS)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "configs" / "tier2_english.yaml"))
    ap.add_argument("--models", nargs="+", default=["nb", "svm", "charcnn"], choices=list(MODEL_ALIASES))
    ap.add_argument("--cv-folds", type=int, default=5)
    ap.add_argument("--no-final", action="store_true")
    args = ap.parse_args()

    config = load_en_config(args.config)
    set_global_seed(int(config["seed"]))
    class_order = config["data"]["class_order"]
    if sorted(class_order) != sorted(EN_TIER2_CLASSES):
        raise SystemExit("data.class_order must list exactly EN_TIER2_CLASSES")
    reports = ensure_dir(config["paths"]["reports_dir"])
    artifacts = Path(config["paths"]["artifacts_dir"])

    # 1. data ---------------------------------------------------------------------------------
    data = pd.read_csv(config["paths"]["data_file"], encoding="utf-8-sig", keep_default_na=False)
    data["rule_fixed"] = data["rule_fixed"].astype(str).str.lower().eq("true")
    pool = data[data["split"] == "pool"].copy()
    s = config["split"]
    # IMC25 labels are noisy: some template families hold rows of different classes -> stratify by family majority
    pool["split"] = assign_family_splits(pool["label_level_1"], pool["group_id"],
                                         {"train": float(s["train_fraction"]), "validation": float(s["validation_fraction"]),
                                          "test": 0.0}, int(config["seed"]),
                                         mixed_families=str(s.get("mixed_families", "error"))).values
    gold = data[data["split"] == "gold_test"].assign(split="test")
    ext = data[data["split"] == "external_test"].copy()
    noisy = data[data["split"] == "noisy_test"].copy()
    frame = pd.concat([pool, gold, ext], ignore_index=True)  # what the trainers see
    counts = pd.crosstab(pd.concat([pool, gold.assign(split="gold_test"), ext, noisy])["label_level_1"],
                         pd.concat([pool, gold.assign(split="gold_test"), ext, noisy])["split"]).reindex(class_order, fill_value=0)
    counts = counts[[c for c in ("train", "validation", "gold_test", "external_test", "noisy_test") if c in counts]]
    counts.loc["TOTAL"] = counts.sum()
    print("Rows per class / split:\n", counts.to_string(), "\n")

    tier1 = None
    tier1_path = Path(config["paths"]["tier1_model"])
    if tier1_path.exists():
        tier1 = joblib.load(tier1_path)
        ext["tier1_prediction"] = tier1.predict(ext["text_clean"].astype(str))
    else:
        print(f"WARNING: tier-1 model not found ({tier1_path}) -> chain tier 1 -> tier 2 skipped")

    # 2-3. train + evaluate ---------------------------------------------------------------------
    models = list(dict.fromkeys(MODEL_ALIASES[m] for m in args.models))
    results: dict[str, dict] = {}
    keep = ["sample_id", "source_dataset", "split", "text_raw", "label_level_1"] + (["tier1_prediction"] if tier1 is not None else [])
    pred_out = pd.concat([gold.assign(split="gold_test"), ext], ignore_index=True)[keep].copy()
    per_class_rows = []
    for name in models:
        print(f"Training {name}...")
        if name == "charcnn":
            from scam_baseline.models.charcnn import train_charcnn
            train_charcnn(frame, config)
        else:
            train_classical_model(frame, config, name)
        model_dir = artifacts / name
        res: dict = {}
        test_preds = []
        for ours, theirs in [("validation", "validation"), *EVAL_SETS.items()]:
            part = frame[frame["split"] == theirs][["sample_id", "label_level_1"]]
            pred = pd.read_csv(model_dir / f"predictions_{theirs}.csv")[["sample_id", "prediction"]]
            merged = part.merge(pred, on="sample_id", how="left")
            res[ours] = metrics(merged["label_level_1"], merged["prediction"], class_order)
            if ours != "validation":
                test_preds.append(merged.set_index("sample_id")["prediction"])
        pred_out[f"{name}_prediction"] = pred_out["sample_id"].map(pd.concat(test_preds))
        if name != "charcnn":
            model = joblib.load(model_dir / "model.joblib")
            res["noisy_test"] = metrics(noisy["label_level_1"], model.predict(noisy["text_clean"].astype(str)), class_order)
            top_features(model, class_order).to_csv(reports / f"top_features_{name}.csv", index=False, encoding="utf-8-sig")
        if tier1 is not None:
            e = pred_out[pred_out["split"] == "external_test"]
            passed = e["tier1_prediction"].eq("scam")
            correct = e[f"{name}_prediction"].eq(e["label_level_1"])
            res["chain"] = {"rows": int(len(e)), "tier1_scam_recall": float(passed.mean()),
                            "tier2_accuracy_when_tier1_passes": float(correct[passed].mean()) if passed.any() else None,
                            "chain_accuracy": float((passed & correct).mean())}
        if args.cv_folds > 1:
            res["grouped_cv"] = grouped_cv(pool, config, name, args.cv_folds)  # train + validation = the whole pool
        for ours in ("gold_test", "external_test"):
            for label, row in res[ours]["per_class"].items():
                per_class_rows.append({"model": name, "set": ours, "class": label,
                                       **{k: row[k] for k in ("support", "precision", "recall", "f1")},
                                       "recall_ci95": row["recall_ci95"]})
        results[name] = res

    # 4. report ---------------------------------------------------------------------------------
    write_json(results, reports / "metrics_tier2_en.json")
    pd.DataFrame(per_class_rows).to_csv(reports / "per_class.csv", index=False, encoding="utf-8-sig")
    pred_out.to_csv(reports / "predictions.csv", index=False, encoding="utf-8-sig")
    comparison = pd.DataFrame([{
        "model": n,
        "cv_macro_f1_mean": r.get("grouped_cv", {}).get("macro_f1_mean"),
        "cv_macro_f1_std": r.get("grouped_cv", {}).get("macro_f1_std"),
        "val_macro_f1": r["validation"]["macro_f1"],
        "gold_macro_f1": r["gold_test"]["macro_f1"],
        "gold_accuracy": r["gold_test"]["accuracy"],
        "gold_group_macro_f1": r["gold_test"]["group_level"]["macro_f1"],
        "smishx_macro_f1": r["external_test"]["macro_f1"],
        "smishx_accuracy": r["external_test"]["accuracy"],
        "noisy_test_macro_f1": r.get("noisy_test", {}).get("macro_f1"),
        "chain_accuracy": r.get("chain", {}).get("chain_accuracy"),
    } for n, r in results.items()])
    comparison.to_csv(reports / "comparison.csv", index=False, encoding="utf-8-sig")
    sort_key = "cv_macro_f1_mean" if comparison["cv_macro_f1_mean"].notna().all() else "val_macro_f1"
    ranked = comparison.sort_values([sort_key, "val_macro_f1"], ascending=False).reset_index(drop=True)
    proposal = ranked.iloc[0]["model"]
    if sort_key == "cv_macro_f1_mean" and len(ranked) > 1 and \
            ranked.iloc[0]["cv_macro_f1_mean"] - ranked.iloc[1]["cv_macro_f1_mean"] < ranked.iloc[0]["cv_macro_f1_std"]:
        proposal += f" (ngang {ranked.iloc[1]['model']}: chênh < 1 std, chọn model đơn giản hơn)"
    build = json.loads(Path(config["paths"]["build_summary"]).read_text(encoding="utf-8"))
    write_summary(reports / "summary.md", counts, results, comparison, class_order, proposal, build, sort_key)
    print(comparison.to_string(index=False))
    print(f"\nSelected by {sort_key}: {proposal}\nReport: {reports / 'summary.md'}")
    if not args.no_final:
        train_final(data, config, ranked.iloc[0]["model"], comparison)


def train_final(data: pd.DataFrame, config: dict, name: str, comparison: pd.DataFrame) -> None:
    """Selected model retrained on every row with a label (pool + noisy test + gold + SmishX) for predict_pipeline.
    Its quality is the CV / gold / SmishX numbers above – this model has no held-out data left."""
    if name == "charcnn":
        print("Final model: CharCNN selected – not supported by predict_pipeline (sklearn only); retrain NB/SVM")
        return
    model = build_naive_bayes(config) if name == "naive_bayes" else build_svm(config)
    model.fit(data["text_clean"].astype(str), data["label_level_1"].astype(str))
    out = ensure_dir(Path(config["paths"]["artifacts_dir"]) / "final")
    joblib.dump(model, out / "model.joblib")
    row = comparison.set_index("model").loc[name]
    write_json({
        "model": name, "language": "en",
        "trained_on": "all English tier-2 rows: IMC25 pool + noisy test (IMC25 labels + rule fix) + gold test + SmishX (human)",
        "training_rows": int(len(data)), "classes": [str(c) for c in model.classes_],
        "class_counts": data["label_level_1"].value_counts().to_dict(),
        "selection": "highest 5-fold grouped CV macro-F1 on the IMC25 pool",
        "cv_macro_f1_mean": None if pd.isna(row["cv_macro_f1_mean"]) else float(row["cv_macro_f1_mean"]),
        "gold_macro_f1": float(row["gold_macro_f1"]), "smishx_macro_f1": float(row["smishx_macro_f1"]),
        "input": "text_clean = normalize_en_placeholders(clean_text(raw message))",
        "config_path": config["_config_path"],
    }, out / "training_metadata.json")
    print(f"Final {name} trained on {len(data)} rows -> {out / 'model.joblib'}")


def write_summary(path, counts, results, comparison, class_order, proposal, build, sort_key) -> None:
    rv = build["imc25_review"]
    lines = [
        "# Tầng 2 tiếng Anh – kết quả train và đánh giá", "",
        "Sinh tự động bởi `scripts/train_tier2_en.py`. Số liệu là %, trừ cột số tin.", "",
        "## 1. Dữ liệu", "",
        "- **train / validation**: tin scam IMC25 thuộc phần train+validation của tầng 1, nhãn IMC25 + sửa bằng luật "
        f"(`other_scam` → gov/prize khi luật khớp; {build['rule_fixed_rows'].get('pool', 0)} tin). Nhãn **có nhiễu**.",
        f"- **gold_test**: {rv['still_scam']} tin IMC25 (phần test) do người rà 30/11 – tập test chính.",
        f"- **external_test**: {build['smishx_review']['still_scam']} tin scam SmishX do người rà – nguồn khác, không có khuôn nào trùng train.",
        "- **noisy_test**: phần còn lại của test IMC25, nhãn IMC25 – chỉ để so với gold (nhãn nhiễu làm điểm lệch bao nhiêu).", "",
        counts.to_markdown(), "",
        "**Chất lượng nhãn IMC25 (đo trên 150 tin đã rà):** "
        f"{rv['not_scam_or_unusable']}/{rv['reviewed_rows']} tin ({100 * rv['not_scam_or_unusable'] / rv['reviewed_rows']:.0f}%) không phải scam "
        f"hoặc không dùng được; trên {rv['still_scam']} tin scam còn lại nhãn loại IMC25 đúng {100 * rv['imc_label_accuracy_on_scam']:.1f}%, "
        f"sau khi sửa bằng luật đúng {100 * rv['fixed_label_accuracy_on_scam']:.1f}% "
        f"(luật sửa {rv['rule_fix_rows_on_gold']} tin, đúng {rv['rule_fix_correct_on_gold']}).", "",
        "## 2. So sánh model", "",
        f"**Quy tắc chọn: {'CV macro-F1 trung bình cao nhất (5 lượt, chia theo khuôn trên train+val)' if sort_key == 'cv_macro_f1_mean' else 'validation macro-F1 (chưa chạy CV)'}**; "
        "chênh < 1 độ lệch thì coi như ngang, chọn model đơn giản hơn. Gold, SmishX, noisy test và chuỗi chỉ để báo cáo.", "",
        "| Model | CV macro-F1 (±std) | Val macro-F1 | Gold macro-F1 | Gold acc | Gold mức nhóm | SmishX macro-F1 | SmishX acc | Noisy test macro-F1 | Chuỗi T1→T2 (SmishX) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in comparison.itertuples():
        cv = f"{fmt(r.cv_macro_f1_mean)} ± {fmt(r.cv_macro_f1_std)}" if not pd.isna(r.cv_macro_f1_mean) else "–"
        lines.append(f"| {r.model} | {cv} | {fmt(r.val_macro_f1)} | {fmt(r.gold_macro_f1)} | {fmt(r.gold_accuracy)} | "
                     f"{fmt(r.gold_group_macro_f1)} | {fmt(r.smishx_macro_f1)} | {fmt(r.smishx_accuracy)} | "
                     f"{fmt(r.noisy_test_macro_f1)} | {fmt(r.chain_accuracy)} |")
    lines += ["", f"**Model được chọn: `{proposal}`**", ""]
    first_chain = next((r["chain"] for r in results.values() if "chain" in r), None)
    if first_chain:
        lines += [f"Chuỗi: tầng 1 (SVM song ngữ) bắt được {fmt(first_chain['tier1_scam_recall'])}% tin scam SmishX; "
                  "đúng = tầng 1 báo scam **và** tầng 2 đoán đúng loại.", ""]
    for key, title in (("gold_test", "3. F1 từng lớp trên gold test"), ("external_test", "4. F1 từng lớp trên SmishX")):
        lines += [f"## {title} (recall k/n, khoảng tin cậy 95%)", "",
                  "| Lớp | n | " + " | ".join(results) + " |", "|---|---|" + "---|" * len(results)]
        for label in class_order:
            n = next(iter(results.values()))[key]["per_class"][label]["support"]
            cells = []
            for r in results.values():
                row = r[key]["per_class"][label]
                ci, hits = row["recall_ci95"], round(row["recall"] * row["support"])
                cells.append(f"F1 {fmt(row['f1'])} · R {hits}/{n}" + (f" [{fmt(ci[0])}–{fmt(ci[1])}]" if ci else ""))
            lines.append(f"| {label} | {n} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += ["Lớp có n < 10 (SmishX: social, gov) chỉ để tham khảo – khoảng tin cậy rất rộng.", "",
              "## 5. File chi tiết", "",
              "- `metrics_tier2_en.json`: mọi chỉ số, ma trận nhầm lẫn 6 lớp và mức nhóm",
              "- `per_class.csv`: precision/recall/F1 từng lớp (gold, SmishX)",
              "- `predictions.csv`: dự đoán từng tin gold + SmishX (kèm tầng 1)",
              "- `top_features_<model>.csv`: từ đặc trưng nhất của từng lớp (kiểm tra lối tắt)",
              "- `artifacts/tier2_en/<model>/`, `artifacts/tier2_en/final/model.joblib` (model cho predict_pipeline)"]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
