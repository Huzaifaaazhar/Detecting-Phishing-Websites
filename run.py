"""Phishing Website Detection Using Incomplete Signals: experiment runner."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from data import load_benchmark
from masking import mask_features, mask_training
from metrics import classification_metrics
from models import build_pipeline, model_specs
from split import split_benchmark


BENCHMARKS = ("websites", "phiusiil")
SEEDS = (31, 57, 83)
RATES = (0.10, 0.20, 0.30)
MEASURES = ("accuracy", "precision", "recall", "f1", "false_positive_rate")


def run_benchmark(key, benchmark, quick):
    train, test = split_benchmark(benchmark)
    if quick:
        rng = np.random.default_rng(42)
        train = rng.choice(train, size=min(2400, len(train)), replace=False)
        test = rng.choice(test, size=min(900, len(test)), replace=False)
    X_train, y_train = benchmark.X.iloc[train], benchmark.y.iloc[train]
    X_test, y_test = benchmark.X.iloc[test], benchmark.y.iloc[test]
    train_groups, test_groups = benchmark.groups[train], benchmark.groups[test]
    audit = {
        **benchmark.audit,
        "train_rows": len(train), "test_rows": len(test),
        "train_phishing": int(y_train.sum()), "test_phishing": int(y_test.sum()),
        "shared_split_groups": len(np.intersect1d(train_groups, test_groups)),
    }

    cv = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=2026)
    folds = list(cv.split(X_train, y_train, train_groups))
    for fit, validate in folds:
        if (np.intersect1d(train_groups[fit], train_groups[validate]).size
                or y_train.iloc[fit].nunique() != 2 or y_train.iloc[validate].nunique() != 2):
            raise RuntimeError("Invalid grouped validation split")

    models = {}
    settings = []
    masked_train = mask_training(X_train, benchmark.page_features, seed=199)
    for name, (estimator, grid) in model_specs().items():
        print(f"{key}: training {name}", flush=True)
        pipeline = build_pipeline(X_train, benchmark.categorical, name, estimator)
        search = GridSearchCV(pipeline, grid, cv=folds, scoring="f1", error_score="raise")
        search.fit(X_train, y_train)
        masked_model = clone(search.best_estimator_).fit(masked_train, y_train)
        models[name, "standard"] = search.best_estimator_
        models[name, "masked"] = masked_model
        settings.append({
            "dataset": key, "model": name, "cv_f1": float(search.best_score_),
            "parameters": search.best_params_,
        })

    cases = [("clean", 0.0, 0)]
    for scenario in ("random", "page_block"):
        for rate in RATES:
            cases.extend((scenario, rate, seed) for seed in (SEEDS[:1] if quick else SEEDS))

    results = []
    for scenario, rate, seed in cases:
        masked_test = mask_features(X_test, benchmark.page_features, scenario, rate, seed)
        added = (masked_test.isna() & X_test.notna()).to_numpy().sum() / X_test.size
        for (name, strategy), model in models.items():
            scores = classification_metrics(y_test, model.predict(masked_test))
            results.append({
                "dataset": key, "model": name, "strategy": strategy,
                "scenario": scenario, "rate": rate, "seed": seed,
                "added_missing_fraction": added, **scores,
            })
    return audit, settings, results


def summarize(results):
    axes = ["dataset", "model", "strategy", "scenario", "rate"]
    aggregation = {"runs": ("seed", "size"),
                   "added_missing_fraction": ("added_missing_fraction", "mean")}
    for metric in MEASURES:
        aggregation[f"{metric}_mean"] = (metric, "mean")
        aggregation[f"{metric}_sd"] = (metric, "std")
    summary = results.groupby(axes, as_index=False).agg(**aggregation)
    # Standard deviations are blank for the single clean run and smoke runs.
    return summary


def main():
    parser = argparse.ArgumentParser(description="Run the offline phishing benchmark")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--dataset", choices=[*BENCHMARKS, "both"], default="both")
    parser.add_argument("--quick", action="store_true", help="Run a reduced smoke experiment")
    args = parser.parse_args()
    keys = BENCHMARKS if args.dataset == "both" else [args.dataset]
    audits, settings, rows = {}, [], []
    with threadpool_limits(limits=2):
        for key in keys:
            audit, params, scores = run_benchmark(key, load_benchmark(key, args.data), args.quick)
            audits[key] = audit
            settings.extend(params)
            rows.extend(scores)

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "audit.json").write_text(json.dumps(audits, indent=2) + "\n", encoding="utf-8")
    (args.output / "model_settings.json").write_text(
        json.dumps(settings, indent=2) + "\n", encoding="utf-8"
    )
    scores = pd.DataFrame(rows)
    scores.to_csv(args.output / "scores.csv", index=False)
    summarize(scores).to_csv(args.output / "summary.csv", index=False)
    print(f"Saved {len(rows)} evaluations to {args.output}", flush=True)


if __name__ == "__main__":
    main()
