from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from sklearn.base import clone

from phishing_study.data import load_benchmark, make_groups
from phishing_study.masking import mask_features, mask_training
from phishing_study.metrics import classification_metrics
from phishing_study.models import build_pipeline, model_specs
from phishing_study.split import split_benchmark


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "data" / "raw"
        cls.websites = load_benchmark("websites", root)
        cls.phiusiil = load_benchmark("phiusiil", root)

    def test_original_labels_and_sizes(self):
        self.assertEqual((len(self.websites.X), int(self.websites.y.sum())), (11055, 4898))
        self.assertEqual((len(self.phiusiil.X), int(self.phiusiil.y.sum())), (235795, 100945))

    def test_identifier_and_proxy_exclusions(self):
        self.assertFalse({"URL", "Domain", "Title", "TLDLegitimateProb"} & set(self.phiusiil.X))
        self.assertNotIn("Statistical_report", self.websites.X)

    def test_group_holdout(self):
        for dataset in (self.websites, self.phiusiil):
            train, test = split_benchmark(dataset)
            self.assertEqual(len(train) + len(test), len(dataset.y))
            self.assertEqual(len(np.intersect1d(dataset.groups[train], dataset.groups[test])), 0)
            self.assertEqual(dataset.y.iloc[test].nunique(), 2)

    def test_grouping_is_transitive_and_keeps_missing_domains_separate(self):
        groups = make_groups(
            pd.Series([1, 2, 2, 3, 4, 5]),
            pd.Series(["a", "a", "b", "b", None, None]),
        )
        self.assertEqual(len(set(groups[:4])), 1)
        self.assertEqual(len(set(groups)), 3)

    def test_all_models_predict_with_missing_values_and_unknown_categories(self):
        X = self.phiusiil.X.iloc[::71].head(230).copy()
        y = self.phiusiil.y.loc[X.index]
        training = mask_training(X, self.phiusiil.page_features, 199)
        stress = mask_features(X.head(30), self.phiusiil.page_features, "page_block", 1, 31)
        stress["TLD"] = "unseen-category-for-test"
        for name, (estimator, _) in model_specs().items():
            model = build_pipeline(X, self.phiusiil.categorical, name, clone(estimator))
            predictions = model.fit(training, y).predict(stress)
            self.assertEqual(len(predictions), 30)
            self.assertTrue(set(predictions) <= {0, 1})


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.X = pd.DataFrame({column: range(20) for column in ["URL", "page", "page2", "metadata"]})

    def test_random_is_reproducible_exact_and_preserves_input(self):
        altered = mask_features(self.X, ["page", "page2"], "random", 0.25, 31)
        replay = mask_features(self.X, ["page", "page2"], "random", 0.25, 31)
        pd.testing.assert_frame_equal(altered, replay)
        self.assertEqual(int(altered.isna().sum().sum()), 20)
        self.assertFalse(self.X.isna().any().any())

    def test_page_block_hides_only_page_fields(self):
        result = mask_features(self.X, ["page", "page2"], "page_block", 0.30, 31)
        self.assertEqual(result.isna().sum().tolist(), [0, 6, 6, 0])
        self.assertTrue(result["page"].isna().equals(result["page2"].isna()))

    def test_clean_is_unchanged_and_invalid_scenarios_raise(self):
        pd.testing.assert_frame_equal(
            self.X, mask_features(self.X, ["page"], "clean", 0, 31)
        )
        with self.assertRaises(ValueError):
            mask_features(self.X, ["page"], "unknown", 0, 31)
        with self.assertRaises(ValueError):
            mask_features(self.X, ["missing_column"], "page_block", 0.25, 31)

    def test_phishing_positive_and_false_positive_denominators(self):
        metrics = classification_metrics([0, 0, 0, 1, 1], [0, 1, 0, 0, 1])
        self.assertEqual([metrics[k] for k in ("tn", "fp", "fn", "tp")], [2, 1, 1, 1])
        self.assertEqual(metrics["recall"], 0.5)
        self.assertAlmostEqual(metrics["false_positive_rate"], 1 / 3)


if __name__ == "__main__":
    unittest.main()
