"""Phishing Website Detection Using Incomplete Signals: exploratory table and charts."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

from data import load_benchmark
from split import split_benchmark


BENCHMARKS = ("websites", "phiusiil")
COLORS = {"standard": "#246593", "masked": "#B0522E"}
MODEL_NAMES = {"logistic": "Logistic regression", "tree": "Decision tree", "forest": "Random forest"}


def training_eda(data_dir, output, datasets=BENCHMARKS):
    rows = []
    for key in datasets:
        data = load_benchmark(key, data_dir)
        train, _ = split_benchmark(data)
        X = data.X.iloc[train].drop(columns=data.categorical)
        # Encoded nominal levels in Phishing Websites have no numeric ordering.
        if X.empty:
            X = pd.get_dummies(data.X.iloc[train].astype(str), dtype=float)
        y = data.y.iloc[train]
        correlation = X.corrwith(y).dropna()
        for feature in correlation.abs().nlargest(10).index:
            rows.append({"dataset": key, "feature": feature,
                         "training_pearson_r": correlation[feature]})
    pd.DataFrame(rows).to_csv(output / "training_eda.csv", index=False)


def plot_dataset(summary, dataset, output):
    data = summary[summary.dataset.eq(dataset)]
    fpr_peak = ((data["false_positive_rate_mean"] +
                 data["false_positive_rate_sd"].fillna(0)) * 100).max()
    fpr_limit = next((scale for scale in (1, 2, 5, 10, 20, 30, 50, 75, 100)
                      if scale >= fpr_peak * 1.08), 100)
    figure, axes = plt.subplots(3, 4, figsize=(14, 9), sharex=True)
    for axis, heading in zip(axes[0], [
        "Random cells · recall", "Random cells · false-positive rate",
        "Page block · recall", "Page block · false-positive rate",
    ]):
        axis.set_title(heading, fontsize=11, weight="bold")
    for index, model in enumerate(MODEL_NAMES):
        axes[index, 0].set_ylabel(MODEL_NAMES[model], fontsize=10)
        model_data = data[data.model.eq(model)]
        for column, (scenario, metric) in enumerate([
            ("random", "recall"), ("random", "false_positive_rate"),
            ("page_block", "recall"), ("page_block", "false_positive_rate"),
        ]):
            axis = axes[index, column]
            for strategy, color in COLORS.items():
                selection = model_data[
                    model_data.strategy.eq(strategy)
                    & model_data.scenario.isin(["clean", scenario])
                ].sort_values("rate")
                line = selection[f"{metric}_mean"] * 100
                spread = selection[f"{metric}_sd"].fillna(0) * 100
                rate = selection.rate * 100
                axis.plot(rate, line, "o-", label=strategy.capitalize(), color=color)
                axis.fill_between(rate, (line - spread).clip(0, 100),
                                  (line + spread).clip(0, 100), color=color, alpha=0.15)
            axis.set_xticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
            limit = 100 if metric == "recall" else fpr_limit
            ticks = [limit * step / 4 for step in range(5)]
            axis.set_ylim(0, limit * 1.01)
            axis.set_yticks(ticks, [f"{tick:g}%" for tick in ticks])
            axis.grid(alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
    title = "Phishing Websites" if dataset == "websites" else "PhiUSIIL"
    figure.suptitle(f"Phishing Website Detection Using Incomplete Signals | {title}", fontsize=16,
                    weight="bold")
    figure.supxlabel("Random: fraction of cells masked. Page block: fraction of rows masked.",
                     y=0.057, fontsize=10)
    figure.tight_layout(rect=(0, 0.085, 1, 0.95))
    figure.savefig(output / f"{dataset}_robustness.png", dpi=150)
    plt.close(figure)



def plot_comparison(summary, output, scenario, metric, filename, title, subtitle):
    data = summary[summary.scenario.eq(scenario) & summary.rate.eq(0.30)]
    figure, axes = plt.subplots(2, 1, figsize=(8.4, 6.9))
    for axis, (dataset, name) in zip(
        axes, [("websites", "Phishing Websites"), ("phiusiil", "PhiUSIIL")]
    ):
        subset = data[data.dataset.eq(dataset)]
        axis.set_title(name, loc="left", fontsize=13, weight="bold", pad=8)
        positions = range(len(MODEL_NAMES))
        for strategy, offset in [("standard", -0.17), ("masked", 0.17)]:
            values = (
                subset[subset.strategy.eq(strategy)].set_index("model")
                .loc[list(MODEL_NAMES), f"{metric}_mean"] * 100
            )
            bars = axis.barh(
                [position + offset for position in positions], values,
                height=0.29, color=COLORS[strategy], label=strategy.capitalize(),
            )
            axis.bar_label(bars, labels=[f"{value:.2f}%" for value in values], padding=4,
                           fontsize=10, color="#182A36")
        limit = 113 if metric == "recall" else max(
            0.6, subset[f"{metric}_mean"].max() * 120
        )
        axis.set_xlim(0, limit)
        if metric == "recall":
            axis.set_xticks(range(0, 101, 20))
        axis.set_yticks(list(positions), list(MODEL_NAMES.values()), fontsize=10)
        axis.invert_yaxis()
        axis.xaxis.set_major_formatter(PercentFormatter(xmax=100))
        axis.set_axisbelow(True)
        axis.grid(axis="x", color="#DCE5EB")
        axis.tick_params(axis="both", length=0, pad=5)
        axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
    figure.text(0.06, 0.96, title, fontsize=17, weight="bold", color="#182A36")
    figure.text(0.06, 0.92, subtitle, fontsize=10.5, color="#43576A")
    handles, _ = axes[0].get_legend_handles_labels()
    labels = ["Standard training", "Masked training"]
    figure.legend(handles, labels, loc="lower center", ncol=2, frameon=False,
                  bbox_to_anchor=(0.50, 0.025))
    figure.subplots_adjust(left=0.26, right=0.96, top=0.83, bottom=0.13, hspace=0.56)
    figure.savefig(output / filename, dpi=160)
    plt.close(figure)


def plot_readme_charts(summary, output):
    comparisons = [
        ("random", "recall", "random_missing_recall.png",
         "How many phishing examples were caught?",
         "Recall when 30% of individual feature values were hidden"),
        ("page_block", "recall", "missing_page_recall.png",
         "How much does losing page information cost?",
         "Recall when all page features were hidden for 30% of test rows"),
        ("random", "false_positive_rate", "random_missing_false_alarms.png",
         "How often were legitimate sites flagged?",
         "False-positive rate with 30% of individual values hidden. Panel scales differ."),
    ]
    for comparison in comparisons:
        plot_comparison(summary, output, *comparison)


def main():
    parser = argparse.ArgumentParser(description="Create aggregate EDA and robustness figures")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    summary = pd.read_csv(args.output / "summary.csv")
    training_eda(args.data, args.output, summary.dataset.unique())
    for dataset in summary.dataset.unique():
        plot_dataset(summary, dataset, args.output)
    if set(BENCHMARKS).issubset(summary.dataset.unique()):
        plot_readme_charts(summary, args.output)


if __name__ == "__main__":
    main()
