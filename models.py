"""Phishing Website Detection Using Incomplete Signals: classifier pipelines."""

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


def model_specs():
    return {
        "logistic": (
            LogisticRegression(solver="liblinear", max_iter=400, random_state=42),
            {"model__C": [0.1, 1.0]},
        ),
        "tree": (
            DecisionTreeClassifier(random_state=42),
            {"model__max_depth": [6, 14], "model__min_samples_leaf": [10]},
        ),
        "forest": (
            RandomForestClassifier(
                n_estimators=32, random_state=42, max_features="sqrt",
                min_samples_leaf=5, n_jobs=2,
            ),
            {"model__max_depth": [8, 14]},
        ),
    }


def build_pipeline(X, categorical, name, estimator):
    numeric = X.columns.difference(categorical, sort=False).tolist()
    categorical_steps = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
        ("encode", OneHotEncoder(handle_unknown="ignore", min_frequency=8, sparse_output=False)),
    ])
    numeric_steps = [("impute", SimpleImputer(strategy="median", keep_empty_features=True))]
    if name == "logistic":
        numeric_steps.append(("scale", StandardScaler()))
    transform = ColumnTransformer([
        ("numeric", Pipeline(numeric_steps), numeric),
        ("categorical", categorical_steps, categorical),
    ])
    return Pipeline([("preprocess", transform), ("model", estimator)])
