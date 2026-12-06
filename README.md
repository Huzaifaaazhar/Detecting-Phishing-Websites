# Phishing Detection with Incomplete Website Features

DS5002 Data Science Tools | FAST-NUCES Karachi  
Khalil (26K-8028), Huzaifa (26K-8042)

A URL might be available even when the page itself fails to load. We tested how much phishing detection suffers when those features are missing, and whether showing models incomplete examples during training helps.

## What we tested

We used two public datasets: Phishing Websites and PhiUSIIL. Both started with complete feature data, so we simulated two kinds of missing information.

- **Random values:** We hid 10%, 20%, or 30% of individual feature values across the test set.
- **Webpage features:** We hid all webpage features for 10%, 20%, or 30% of test rows. The other features in those rows stayed available.

We trained logistic regression, a decision tree, and a random forest. Each had a standard version trained on complete data and a masked version trained on a mix of complete and incomplete rows. Both versions saw the same test rows and the same missing values. We repeated each missing-data test with three masks.

| Dataset | Raw rows | Predictors used | Phishing rows | Train | Test | Test phishing |
|---|---:|---:|---:|---:|---:|---:|
| Phishing Websites | 11,055 | 29 | 4,898 | 8,846 | 2,209 | 978 |
| PhiUSIIL | 235,795 | 48 | 100,945 | 188,637 | 47,158 | 20,189 |

Exact domains and identical feature patterns stay together when splitting the data. The smaller dataset has no domain column, so its groups use feature patterns alone. We held out one fold of a five-fold grouped split and chose model settings using phishing F1 in three-fold cross-validation on the training set. Missing numeric values were filled with the training median and categorical values with the most frequent category. We one-hot encoded categorical values and scaled the numeric inputs for logistic regression.

## Findings

Masked training caught more phishing examples in **34 of 36** missing-data comparisons. It improved F1 in **30 of 36**. In **3 of 36**, recall improved while the false-positive rate stayed the same or fell.

### When individual values go missing

![Recall by model with 30 percent of feature values hidden](results/random_missing_recall.png)

The biggest jump here was the PhiUSIIL decision tree. It went from catching **75.46%** of phishing examples to **98.02%** after masked training. On Phishing Websites, all three models gained about five to six percentage points.

### When webpage features are unavailable

![Recall by model when webpage features are hidden for 30 percent of rows](results/missing_page_recall.png)

The PhiUSIIL random forest went from **91.31%** to **99.51%** recall. The standard logistic regression on the same dataset was already at **99.83%**, so this kind of missingness affected the models differently.

### How often legitimate sites get flagged

![False-positive rates with 30 percent of individual values hidden](results/random_missing_false_alarms.png)

On Phishing Websites, the random forest's false-positive rate rose from **2.71%** to **4.82%** in the random test. PhiUSIIL logistic regression was one case where the trade-off went the other way. Its recall rose from **95.36%** to **98.28%**, and its false-positive rate fell from **0.40%** to **0.27%**. The panels use different horizontal scales because false alarms were much rarer in PhiUSIIL.

### Full comparison at 30% missingness

Each cell shows **standard / masked**, in percent. The clean F1 column uses the complete test data. Missing-data columns average three runs. FPR means false-positive rate.

| Dataset / model | Clean F1, standard / masked | Random recall, standard / masked | Random FPR, standard / masked | Page recall, standard / masked | Page FPR, standard / masked |
|---|---:|---:|---:|---:|---:|
| Phishing Websites / Logistic regression | 92.16 / 91.84 | 70.28 / 76.11 | 3.87 / 5.33 | 87.29 / 90.73 | 5.20 / 7.04 |
| Phishing Websites / Decision tree | 91.20 / 89.61 | 68.78 / 74.98 | 5.06 / 7.09 | 83.13 / 87.39 | 6.23 / 8.45 |
| Phishing Websites / Random forest | 93.12 / 91.80 | 72.60 / 77.23 | 2.71 / 4.82 | 87.56 / 91.10 | 3.82 / 7.45 |
| PhiUSIIL / Logistic regression | 99.95 / 99.92 | 95.36 / 98.28 | 0.40 / 0.27 | 99.83 / 99.75 | 1.15 / 0.14 |
| PhiUSIIL / Decision tree | 99.84 / 99.72 | 75.46 / 98.02 | 0.12 / 0.48 | 85.11 / 99.32 | 0.09 / 0.22 |
| PhiUSIIL / Random forest | 99.94 / 99.93 | 91.74 / 99.33 | 0.00 / 0.08 | 91.31 / 99.51 | 0.01 / 0.26 |

## Conclusion

Training with incomplete examples helped the models catch more phishing when features were missing. That came with a trade-off: in most cases where recall improved, more legitimate sites were flagged too. For a detector that sends alerts to a reviewer, the choice depends on both how many phishing sites it misses and how many false alarms the reviewer can handle. The size of that trade-off varied by model, dataset, and the kind of information that was missing.

## Limitations

These results come from one held-out split per dataset. The masks imitate two ways information can go missing in practice. Phishing Websites also has repeated patterns and conflicting labels, and PhiUSIIL may contain related subdomains that have different exact domain names. The [feature notes](docs/feature_policy.md) list the fields excluded from training.

## Run it locally

Use Python 3.11 or later. From the repository root:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m phishing_study.run --quick --output smoke_results
python -m phishing_study.run
python -m phishing_study.report
```

The code reads the copies under `data/raw` offline. Raw URLs, domains and titles are excluded from model inputs.

## Result files

- [Dataset audit](results/audit.json), [training-only EDA](results/training_eda.csv)
  and [feature exclusions](docs/feature_policy.md).
- [Selected settings and cross-validation F1](results/model_settings.json).
- [Per-mask metrics and confusion counts](results/scores.csv),
  [means and mask-draw standard deviations](results/summary.csv).
- Full curves across all missingness levels for [Phishing Websites](results/websites_robustness.png)
  and [PhiUSIIL](results/phiusiil_robustness.png).

## Dataset sources

Both files are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- **Training Dataset.arff** — Mohammad, R. and McCluskey, L. (2012), *Phishing Websites*. UCI Machine Learning Repository, [dataset 327](https://archive.ics.uci.edu/dataset/327/phishing+websites), [DOI](https://doi.org/10.24432/C51W2X).
- **PhiUSIIL_Phishing_URL_Dataset.csv** — Prasad, A. and Chandra, S. (2024), *PhiUSIIL Phishing URL (Website)*. UCI Machine Learning Repository, [dataset 967](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset), [paper DOI](https://doi.org/10.1016/j.cose.2023.103545).
