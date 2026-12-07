"""Phishing Website Detection Using Incomplete Signals: dataset loading, label mapping, grouping and audit."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class Benchmark:
    X: pd.DataFrame
    y: pd.Series
    groups: np.ndarray
    categorical: list
    page_features: list
    audit: dict


WEBSITE_PAGE = [
    "Favicon", "Request_URL", "URL_of_Anchor", "Links_in_tags", "SFH",
    "Submitting_to_email", "Redirect", "on_mouseover", "RightClick",
    "popUpWidnow", "Iframe",
]
PHI_PAGE = [
    "LineOfCode", "LargestLineLength", "HasTitle", "DomainTitleMatchScore",
    "URLTitleMatchScore", "HasFavicon", "Robots", "IsResponsive",
    "NoOfURLRedirect", "NoOfSelfRedirect", "HasDescription", "NoOfPopup",
    "NoOfiFrame", "HasExternalFormSubmit", "HasSocialNet", "HasSubmitButton",
    "HasHiddenFields", "HasPasswordField", "Bank", "Pay", "Crypto",
    "HasCopyrightInfo", "NoOfImage", "NoOfCSS", "NoOfJS", "NoOfSelfRef",
    "NoOfEmptyRef", "NoOfExternalRef",
]
PHI_EXCLUDED = [
    "FILENAME", "URL", "Domain", "Title", "TLDLegitimateProb",
    "URLSimilarityIndex", "URLCharProb",
]


def read_arff(path):
    names = []
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            line = line.strip()
            if line.lower().startswith("@attribute "):
                names.append(line.split()[1])
            if line.lower() == "@data":
                return pd.read_csv(stream, names=names, na_values="?", skipinitialspace=True)
    raise ValueError("ARFF file has no @data section")


def make_groups(vectors, domains):
    vector_ids, distinct = pd.factorize(vectors)
    if domains is None:
        return vector_ids
    domain_ids, _ = pd.factorize(domains)
    parents = np.arange(len(distinct))

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    first_vector = {}
    for vector, domain in zip(vector_ids, domain_ids):
        if domain >= 0:
            prior = first_vector.setdefault(domain, vector)
            parents[root(vector)] = root(prior)
    return parents.take([root(vector) for vector in vector_ids])


def load_benchmark(key, data_dir):
    data_dir = Path(data_dir)
    domain = None
    if key == "websites":
        raw = read_arff(data_dir / "Training Dataset.arff")
        target, mapping = "Result", {-1: 1, 1: 0}
        excluded = ["Statistical_report"]
        page_features = WEBSITE_PAGE
        categorical = raw.columns.drop([target, *excluded]).tolist()
    elif key == "phiusiil":
        raw = pd.read_csv(
            data_dir / "PhiUSIIL_Phishing_URL_Dataset.csv",
            dtype={"FILENAME": "string", "URL": "string", "Domain": "string", "Title": "string"},
            keep_default_na=False, na_values=[""],
        )
        target, mapping = "label", {0: 1, 1: 0}
        excluded = PHI_EXCLUDED
        page_features = PHI_PAGE
        categorical = ["TLD"]
        domain = raw["Domain"].str.strip().str.lower().str.rstrip(".")
        domain = domain.where(domain.ne(""))
    else:
        raise ValueError("Unknown benchmark")

    y = raw[target].map(mapping)
    if y.isna().any() or y.nunique() != 2:
        raise ValueError(f"{key} has missing or invalid class labels")
    y = y.astype(int)
    X = raw.drop(columns=[target, *excluded]).copy()
    if key == "phiusiil":
        X["TLD"] = X["TLD"].astype(object).where(X["TLD"].notna(), np.nan)
    numeric = X.select_dtypes(include="number")
    if np.isinf(numeric.to_numpy()).any():
        raise ValueError(f"{key} has infinite feature values")
    unexpected = set(X.select_dtypes(exclude="number").columns) - set(categorical)
    if unexpected:
        raise ValueError(f"{key} has unexpected nonnumeric columns: {sorted(unexpected)}")
    if key == "websites" and not X.stack().isin([-1, 0, 1]).all():
        raise ValueError("Phishing Websites contains invalid categorical levels")

    vectors = pd.util.hash_pandas_object(X, index=False)
    conflicts = y.groupby(vectors).nunique().gt(1)
    groups = make_groups(vectors, domain)
    audit = {
        "source_rows": len(X),
        "source_columns": len(raw.columns),
        "predictors": X.shape[1],
        "phishing_rows": int(y.sum()),
        "legitimate_rows": int(y.eq(0).sum()),
        "missing_source_values": int(raw.isna().sum().sum()),
        "missing_predictor_values": int(X.isna().sum().sum()),
        "exact_duplicate_rows": int(raw.duplicated().sum()),
        "missing_predictors_by_feature": {
            name: int(count) for name, count in X.isna().sum().items() if count
        },
        "duplicate_predictor_rows": int(vectors.duplicated().sum()),
        "predictor_patterns_with_conflicting_labels": int(conflicts.sum()),
        "split_groups": int(len(np.unique(groups))),
        "excluded_columns": excluded,
        "page_feature_count": len(page_features),
    }
    if domain is not None:
        audit.update(
            missing_domain_rows=int(domain.isna().sum()),
            duplicate_url_rows=int(raw["URL"].dropna().duplicated().sum()),
            unique_domains=int(domain.nunique()),
        )
    # Preserve repeated observations and conflicting labels within one split group.
    return Benchmark(X, y, groups, categorical, page_features, audit)


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Print aggregate dataset checks")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    audits = {key: load_benchmark(key, args.data).audit for key in ("websites", "phiusiil")}
    print(json.dumps(audits, indent=2))
