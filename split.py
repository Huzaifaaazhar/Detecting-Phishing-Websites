"""Phishing Website Detection Using Incomplete Signals: grouped train/test holdout."""

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold


def split_benchmark(benchmark, seed=42):
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    train, test = next(splitter.split(benchmark.X, benchmark.y, benchmark.groups))
    if np.intersect1d(benchmark.groups[train], benchmark.groups[test]).size:
        raise RuntimeError("Train and test groups overlap")
    if benchmark.y.iloc[train].nunique() != 2 or benchmark.y.iloc[test].nunique() != 2:
        raise RuntimeError("Both holdout partitions must contain both classes")
    return train, test
