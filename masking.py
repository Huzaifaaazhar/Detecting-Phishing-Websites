"""Phishing Website Detection Using Incomplete Signals: controlled hiding of features."""

import numpy as np


def mask_features(X, page_features, scenario, rate, seed):
    if not 0 <= rate <= 1:
        raise ValueError("Missingness rate must be between zero and one")
    if scenario not in {"clean", "random", "page_block"}:
        raise ValueError("Unknown missingness scenario")
    if scenario == "clean" or rate == 0:
        return X.copy()
    rng = np.random.default_rng(seed)
    if scenario == "random":
        shape = X.shape
        positions = rng.choice(X.size, size=round(rate * X.size), replace=False)
        mask = np.zeros(X.size, dtype=bool)
        mask[positions] = True
        return X.mask(mask.reshape(shape))

    rows = rng.choice(len(X), size=round(len(X) * rate), replace=False)
    mask = np.zeros(X.shape, dtype=bool)
    columns = X.columns.get_indexer(page_features)
    if (columns < 0).any() or not len(columns):
        raise ValueError("Page block must reference existing features")
    mask[np.ix_(rows, columns)] = True
    return X.mask(mask)


def mask_training(X, page_features, seed):
    order = np.random.default_rng(seed).permutation(len(X))
    count = len(X) // 4
    random_rows, page_rows = order[:count], order[count:2 * count]
    mixed = X.copy()
    for rows, scenario, rate in [
        (random_rows, "random", 0.30),
        (page_rows, "page_block", 1.00),
    ]:
        masked = mask_features(X.iloc[rows], page_features, scenario, rate, seed)
        for column in masked.columns[masked.isna().any()]:
            if mixed[column].dtype != masked[column].dtype:
                mixed[column] = mixed[column].astype(masked[column].dtype)
            mixed.loc[masked.index, column] = masked[column]
    return mixed
