<div align="center">

<img src="docs/FAST-NU.png" alt="National University of Computer and Emerging Sciences logo" width="220">

<p><b>Course:</b> DS5002 Data Science Tools&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>Instructor:</b> Waqas Arif</p>

<h1>Phishing Website Detection Using Incomplete Signals</h1>

<p>
<b>Name:</b> Khalil&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>Roll No:</b> 26K-8028<br>
<b>Name:</b> Huzaifa&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>Roll No:</b> 26K-8042
</p>

<p><a href="https://github.com/Huzaifaaazhar/Detecting-Phishing-Websites">https://github.com/Huzaifaaazhar/Detecting-Phishing-Websites</a></p>

</div>

---

## Contents

1. [The business problem](#1-the-business-problem)
2. [Our proposed solution](#2-our-proposed-solution)
3. [The data](#3-the-data)
4. [Algorithms: what we tried, what we did not, and why](#4-algorithms-what-we-tried-what-we-did-not-and-why)
5. [Every design decision, and why we made it](#5-every-design-decision-and-why-we-made-it)
6. [Results](#6-results)
7. [What our choices achieve](#7-what-our-choices-achieve)
8. [Who did what](#8-who-did-what)
9. [Impact, what we achieved, and what we will do next](#9-impact-what-we-achieved-and-what-we-will-do-next)
10. [Limitations](#10-limitations)
11. [Run it locally](#11-run-it-locally)
12. [References and dataset sources](#12-references-and-dataset-sources)

---

## 1. The business problem

### 1.1 What exactly is the problem?

Phishing is fraud by impersonation. An attacker builds a website (or sends a message pointing to one) that looks like a bank, a shop, a delivery service or a company login page, so that the visitor hands over a password, card number or personal data. Banks, email providers, browser makers and company security teams therefore run **phishing detectors**: models that look at a web address and the page behind it and decide *phishing* or *legitimate*.

Those detectors use features such as the length of the URL, whether it uses an IP address, how many subdomains it has, whether it uses HTTPS, and what the page itself contains (login forms, hidden fields, pop-ups, iframes, links to other sites).

These are the **signals** a detector reads. *Incomplete signals* means that some of them are not available when the decision has to be made.

Here is the business problem we studied. **Detectors are built and judged on complete feature sets, but in operation the features are often incomplete.** A URL can be known when the page behind it fails to load, times out, is blocked, or is not fetched at all because a fast first-pass decision is needed. When page features are missing, a detector trained and tested only on complete data may lose a large share of its ability to catch phishing, and nobody will notice until a phishing site gets through.

We turned that into three concrete questions:

1. How much does detection suffer when features go missing?
2. Does it matter *which* features go missing (scattered individual values, or the whole page at once)?
3. Can a cheap change in training, showing the model incomplete examples, repair the damage, and what does it cost in false alarms?

### 1.2 How is it affecting the industry?

- **Scale.** Phishing and spoofing was the most reported crime type in the FBI Internet Crime Complaint Center's 2024 report, with more than 193,000 complaints. Total reported losses from all internet crime that year were $16.6 billion, up 33% on the year before. Phishing is only one part of that total, but it is the most common way in. The Anti-Phishing Working Group (APWG) recorded roughly 0.85 to 1.13 million phishing attacks in each quarter of 2025. (Sources in [section 12](#12-references-and-dataset-sources).)
- **Two kinds of error, both costly.** A *missed* phishing site (false negative) means a victim, a fraud loss, a support case and damage to the impersonated brand. A *false alarm* (false positive) means a legitimate site or email is blocked, a customer is annoyed and an analyst spends time on it. A detector that is "99% accurate on complete data" says nothing about either cost once features start to disappear.
- **A moving target.** Attackers adapt. A page that is hard to fetch or inspect is a gap that a detector depending on page features cannot cover. This is exactly the situation we simulate.

### 1.3 Who benefits from the problem, and who is affected by it?

| Group | Relationship to the problem |
|---|---|
| **Attackers** | They benefit. Phishing is cheap to run, easy to repeat and hard to trace, and every gap in detection (including detectors that weaken when information is missing) raises their success rate. |
| **Ordinary users** | Harmed: stolen credentials, drained accounts, identity theft. |
| **Banks, payment and e-commerce companies** | Harmed: fraud losses, reimbursements, loss of customer trust, impersonation of their brand. |
| **Email providers, browser vendors, security teams** | Carry the cost of defence: they must catch more phishing without flooding users and analysts with false alarms. |
| **Governments and public services** | Harmed when citizens' accounts and public-service logins are imitated. |

**Who benefits from a solution:** the defenders above, and indirectly every user, because a detector that stays reliable when information is missing lets more phishing be stopped earlier.

### 1.4 What impact is it having on the world?

Money is stolen from individuals and companies at a scale of billions of dollars a year. Stolen credentials are a common first step toward larger incidents against organisations. Beyond direct loss, phishing erodes trust in online banking, shopping and public services. Because the harm falls on whoever is least able to spot a convincing fake, improving detection when information is scarce matters for the weakest links as well as for large defenders.

---

## 2. Our proposed solution

### 2.1 The idea

Treat missing information as **an expected operating condition, not an error case**. We (1) *measure* how badly standard detectors degrade when features are hidden, (2) *train* detectors on deliberately incomplete examples so they learn to decide with less, and (3) *report the benefit and its price* honestly, on a test set that is guaranteed not to leak from the training set.

### 2.2 How the solution works, step by step

| Step | What we do | Why we do it |
|---|---|---|
| 1 | **Audit the data**: row counts, class balance, duplicates, conflicting labels, missing values. | If the data has repeated rows or mislabelled patterns, every later number is suspect. We need to know before we model. |
| 2 | **Normalise labels** so phishing is always 1, and **remove columns** that identify a site (URL, domain, title, file name) or whose origin we cannot verify. | The two datasets use opposite label conventions. Identifiers let a model memorise sites instead of learning what makes a site suspicious. |
| 3 | **Split by group**: identical feature rows (and, in PhiUSIIL, rows from the same domain) stay on the same side. | Without it, a copy of a training row can sit in the test set and flatter the score. |
| 4 | **Simulate two kinds of missing information** on the test set at 10%, 20% and 30%. | One kind imitates individual fields failing; the other imitates the page failing to load. They stress the model differently. |
| 5 | **Build pipelines** that fill missing values (median for numbers, most frequent for categories), encode categories, and scale only where needed. | A detector has to produce a decision even when a value is absent. Fitting these steps inside the pipeline stops test information leaking into training. |
| 6 | **Tune each model** on the training set only, using grouped 3-fold cross-validation scored on phishing F1. | The test set stays untouched until the final scoring, so the results are honest. |
| 7 | **Train two versions of each model**: *standard* (complete data) and *masked* (a mix of complete and incomplete rows). | This isolates the one thing we want to test: does training on incomplete examples help? Same settings, same models, different training data. |
| 8 | **Score both versions on identical test sets and identical masks**, repeating each setting with three random masks. | Fair comparison, and a measure of how much the answer depends on which cells happened to be hidden. |
| 9 | **Report recall, false-positive rate, F1, precision and accuracy**, with phishing as the positive class. | Recall tells us how much phishing we catch; the false-positive rate tells us what that costs. Accuracy alone would hide both. |
| 10 | **Plot and tabulate** the comparison, and write down limits. | So a reader can see the trade-off and judge whether it is worth taking. |

### 2.3 How it copes with the problem

- **Before** (standard training): when features are hidden, the model sees imputed values it never learned to treat as unreliable, and its recall drops. With 30% of individual values hidden, the standard models lost between 4.6 and 24.4 percentage points of recall (section 6).
- **After** (masked training): because half of the training rows are incomplete, the model has already practised deciding when the strongest signals are absent. Recall rose in 34 of the 36 comparisons.
- **The price** is stated, not hidden: in most cases more legitimate sites are flagged, and clean-data F1 falls slightly. The solution is therefore a *choice* with a known price, which is what a business needs to decide.

---

## 3. The data

We used two public UCI datasets and analysed them **separately**, because their feature definitions differ. The second, larger dataset checks whether the trends in the first are consistent.

| Dataset | Raw rows | Predictors used | Phishing rows | Train | Test | Test phishing | Page features |
|---|---:|---:|---:|---:|---:|---:|---:|
| Phishing Websites | 11,055 | 29 | 4,898 | 8,846 | 2,209 | 978 | 11 |
| PhiUSIIL | 235,795 | 48 | 100,945 | 188,637 | 47,158 | 20,189 | 28 |

Neither dataset has missing values, so all missingness in our experiments is added on purpose.

**What the audit found** (`python data.py`, saved in [results/audit.json](results/audit.json)):

- Phishing Websites: 5,206 rows repeat an earlier row exactly, 5,429 rows repeat an earlier set of predictor values, and 63 predictor patterns appear with *both* labels.
- PhiUSIIL: 34,517 rows repeat an earlier set of predictor values, 425 URLs repeat, and there are 220,086 distinct domains among 235,795 rows.
- These counts are the reason the split works on **groups** (5,626 and 188,948 of them) and not on single rows.

**What we removed and why** (details in [docs/feature_policy.md](docs/feature_policy.md)):

- `Statistical_report` (Phishing Websites): a potential reputation or blacklist proxy.
- `FILENAME`, `URL`, `Domain`, `Title` (PhiUSIIL): identifiers a model could memorise.
- `TLDLegitimateProb`, `URLSimilarityIndex`, `URLCharProb` (PhiUSIIL): derived scores whose construction we cannot recreate. We removed them conservatively, without claiming that they leak labels.

**What "page features" means.** We list the features that can only be known after the page has been fetched: 11 in Phishing Websites (for example `Favicon`, `Request_URL`, `URL_of_Anchor`, `SFH`, `Iframe`) and 28 in PhiUSIIL (for example `HasSubmitButton`, `HasHiddenFields`, `HasPasswordField`, `NoOfJS`). Everything else (URL length, HTTPS, subdomains) is available from the address alone. The page-missing scenario hides exactly these.

**Exploratory analysis on the training split only** ([results/training_eda.csv](results/training_eda.csv)): in PhiUSIIL, 8 of the 10 features most correlated with the label are page features (for example `HasSocialNet` r = -0.78, `HasCopyrightInfo` r = -0.74, `HasDescription` r = -0.69). In Phishing Websites the strongest are `SSLfinal_State` and `URL_of_Anchor`, and only the latter is a page feature. This is consistent with what we later saw: losing the page hurt PhiUSIIL's standard decision tree far more than it hurt the Phishing Websites models. Correlation is descriptive and does not drive any model selection.

---

## 4. Algorithms: what we tried, what we did not, and why

### 4.1 The three we tried, and why these three

We tried **logistic regression, a decision tree and a random forest**. They are three different ways of using the same features, so any difference in how they cope with missing values reflects the model family and not a quirk of one method. Together they form a ladder from a simple linear baseline to a single readable tree to an ensemble of trees, and they match the "conventional machine learning, modest hyperparameter searches" scope our project proposal set.

| Model | Why we chose it | Settings searched | Chosen (both datasets) | CV F1: Websites / PhiUSIIL |
|---|---|---|---|---|
| **Logistic regression** | Fast, standard baseline, easy to explain: each feature gets one weight. It tells us whether a simple model can cope. Needs scaled inputs, so it is the only model with a scaler. | `C` in {0.1, 1.0} | `C` = 1.0 | 0.9302 / 0.9994 |
| **Decision tree** | A readable set of if-then rules. We expected it to be the most fragile: each decision path depends on particular features, and a hidden feature breaks the path. | `max_depth` in {6, 14}, `min_samples_leaf` = 10 | depth 14 | 0.9188 / 0.9976 |
| **Random forest** | A standard strong performer on tabular data. Averaging 32 trees that each use different features should reduce dependence on any single feature. | `max_depth` in {8, 14}, 32 trees, `min_samples_leaf` = 5 | depth 14 | 0.9363 / 0.9992 |

**What each model showed** (full numbers in [section 6](#6-results)):

- **Logistic regression** was the steadiest on PhiUSIIL. Its standard version lost only 4.6 recall points under 30% random missingness and almost nothing when the page was hidden. It was the only model where masked training sometimes improved recall *and* kept or reduced false alarms (3 of its 12 comparisons, all on PhiUSIIL).
- **Decision tree** was the most fragile, as expected. On PhiUSIIL its recall fell from 99.82% (complete data) to 75.46% with 30% random missingness, and to 85.11% with the page hidden. It gained the most from masked training: up to 98.02% and 99.32%.
- **Random forest** had the best complete-data F1 on Phishing Websites (93.12%). Masked training raised its recall in all 12 comparisons, but its false-positive rate rose in every one of them.

Recall rose with masked training in 12 of 12 comparisons for the tree, 12 of 12 for the forest and 10 of 12 for logistic regression. F1 rose in 11, 8 and 11 of 12 respectively.

### 4.2 Algorithms we did not include, and why

We did **not** run any of the following. The reasons below are our design reasoning (scope, cost and what we wanted the study to isolate), not measured results.

| Not tried | Why not |
|---|---|
| **Neural networks / deep learning** | The proposal puts deep learning out of scope. The data is tabular, where tree ensembles are usually competitive, and neural networks are harder to explain to a reviewer, which matters for a detector whose alerts people must act on. |
| **Gradient boosting (XGBoost, LightGBM, HistGradientBoosting)** | Likely the strongest tabular models, but several of them handle missing values natively. That would change what we measure: the library's own missing-value handling instead of our imputation plus masked training. It is the first model family we would add (section 9). |
| **Support vector machines** | Kernel SVMs get expensive as rows grow, and PhiUSIIL has 188,637 training rows. A linear SVM behaves much like logistic regression, so it would add little new information. |
| **k-nearest neighbours** | Predicting needs a comparison against all training rows, which is slow on 188,637 rows. Distances also become ill-defined when values are missing or one-hot encoded. |
| **Naive Bayes** | Handles missing values naturally, but assumes the features are independent. URL and page features are strongly related, for example URL length and special-character counts. |
| **Text models on raw URLs or page titles** | We removed raw URLs, domains and titles on purpose, so the model must learn from structural features and not memorise sites. Live collection of web pages is also outside our scope. |
| **Advanced imputation (k-NN imputer, iterative imputation)** | Median and most-frequent fill are cheap on 235,795 rows and easy to fit inside each fold. We wanted one simple, transparent fill rule shared by all models, so that differences come from the training strategy. |

---

## 5. Every design decision, and why we made it

| Decision | What we did | Why | What it buys |
|---|---|---|---|
| **Group split** | One fold of a 5-fold grouped, stratified split is the test set (seed 42). Rows with identical features (and the same domain, in PhiUSIIL) stay together. | Duplicates are common in both datasets. | Test scores are not inflated by seeing a copy of the same row in training. We check that no group is shared and fail loudly if one is. |
| **Tuning only inside training** | Grouped 3-fold cross-validation (seed 2026), scored on phishing F1. | Using the test set to tune would leak. F1 balances recall and precision for the class we care about. | The test set is touched once, at the end. |
| **Pipelines** | Imputer, encoder, scaler and model are one scikit-learn `Pipeline`. | Fitting a preprocessing step on all data before splitting leaks. | Each cross-validation fold learns its own fills. |
| **Fill rules** | Median for numbers, most frequent for categories; categories one-hot encoded (`handle_unknown="ignore"`, `min_frequency=8`); scaling only for logistic regression. | A model must decide even when a value is absent. Trees do not care about feature scale; logistic regression does. Unseen or very rare categories should not crash or dominate. | Every model can score any row, including ones with unseen categories. |
| **Two kinds of missingness** | *Random*: hide exactly `round(rate x cells)` cells. *Page block*: hide all page features for exactly `round(rate x rows)` rows. | Fields failing one by one and a page failing as a whole are different real-world events. | We can tell which is more damaging per model and dataset. Exact counts mean "30%" is exactly 30%. |
| **Rates and repeats** | 10%, 20%, 30%; three mask seeds (31, 57, 83) for each; the clean test is a single run. | One mask could be lucky or unlucky. A clean test has no randomness. | We can report the mean and the spread across masks ([results/summary.csv](results/summary.csv)). |
| **Masked-training mix** | 25% of training rows with 30% of cells hidden, 25% with all page features hidden, 50% left complete. | Training only on incomplete rows would sacrifice complete-data performance. Including both kinds lets one model cover both. | Half of the data keeps the model anchored on complete rows. We did not tune this mix (see limitations). |
| **Same settings for both versions** | The masked model is a clone of the tuned standard model, refit on masked training data. | If each were tuned separately, a difference might come from tuning and not from the training data. | The comparison isolates the effect of masked training. |
| **Metrics** | Recall, precision, F1, false-positive rate and accuracy, from confusion counts, with phishing as the positive class. | Accuracy hides the trade-off. Recall measures the missed-phishing cost; false-positive rate measures the false-alarm cost. | A reader can weigh both costs for their own setting. |
| **Fixed seeds** | Every random step has a recorded seed. | Results must be reproducible. | The same command gives the same numbers. |
| **Nine automated tests** | Dataset sizes, exclusions, group split, transitive grouping, masking exactness, clean passthrough, metric denominators, prediction with unseen categories. | A silent bug (a flipped label, a leaked group) would invalidate every result. | Mistakes fail loudly, not quietly. |

---

## 6. Results

### 6.1 Headline

Masked training caught more phishing in **34 of 36** missing-data comparisons. It improved F1 in **30 of 36**. In only **3 of 36**, recall improved while the false-positive rate stayed the same or fell. (The 36 comparisons are 2 datasets x 3 models x 2 missingness types x 3 rates.)

### 6.2 How bad is the problem without our solution?

Standard models were fine on complete data and lost recall as features disappeared. Recall points lost at 30% missingness, relative to the complete test set:

| Dataset / model | 30% of values hidden at random | All page features hidden for 30% of rows |
|---|---:|---:|
| Phishing Websites / Logistic regression | -21.13 | -4.12 |
| Phishing Websites / Decision tree | -22.32 | -7.98 |
| Phishing Websites / Random forest | -18.71 | -3.75 |
| PhiUSIIL / Logistic regression | -4.57 | -0.09 |
| PhiUSIIL / Decision tree | -24.35 | -14.71 |
| PhiUSIIL / Random forest | -8.15 | -8.59 |

### 6.3 When individual values go missing

![Recall by model with 30 percent of feature values hidden](results/random_missing_recall.png)

The biggest jump was the PhiUSIIL decision tree. It went from catching **75.46%** of phishing examples to **98.02%** after masked training. On Phishing Websites all three models gained between 4.6 and 6.2 percentage points.

### 6.4 When webpage features are unavailable

![Recall by model when webpage features are hidden for 30 percent of rows](results/missing_page_recall.png)

The PhiUSIIL random forest went from **91.31%** to **99.51%** recall. The standard logistic regression on the same dataset was already at **99.83%**, so this kind of missingness affected the models differently.

### 6.5 How often legitimate sites get flagged (the price)

![False-positive rates with 30 percent of individual values hidden](results/random_missing_false_alarms.png)

On Phishing Websites, the random forest's false-positive rate rose from **2.71%** to **4.82%** in the random test. That is roughly 27 versus 48 legitimate sites wrongly flagged per 1,000. PhiUSIIL logistic regression was one case where the trade-off went the other way: its recall rose from **95.36%** to **98.28%** and its false-positive rate fell from **0.40%** to **0.27%**. The panels use different horizontal scales because false alarms were much rarer in PhiUSIIL.

Masked training also cost a little on **complete** data. Clean F1 fell slightly (for Phishing Websites: logistic 92.16 to 91.84, tree 91.20 to 89.61, forest 93.12 to 91.80; PhiUSIIL changed by 0.12 points or less), and the clean false-positive rate rose on Phishing Websites (for example the forest, 3.82% to 7.39%).

### 6.6 Full comparison at 30% missingness

Each cell shows **standard / masked**, in percent. The clean F1 column uses the complete test data. Missing-data columns average three runs. FPR means false-positive rate.

| Dataset / model | Clean F1, standard / masked | Random recall, standard / masked | Random FPR, standard / masked | Page recall, standard / masked | Page FPR, standard / masked |
|---|---:|---:|---:|---:|---:|
| Phishing Websites / Logistic regression | 92.16 / 91.84 | 70.28 / 76.11 | 3.87 / 5.33 | 87.29 / 90.73 | 5.20 / 7.04 |
| Phishing Websites / Decision tree | 91.20 / 89.61 | 68.78 / 74.98 | 5.06 / 7.09 | 83.13 / 87.39 | 6.23 / 8.45 |
| Phishing Websites / Random forest | 93.12 / 91.80 | 72.60 / 77.23 | 2.71 / 4.82 | 87.56 / 91.10 | 3.82 / 7.45 |
| PhiUSIIL / Logistic regression | 99.95 / 99.92 | 95.36 / 98.28 | 0.40 / 0.27 | 99.83 / 99.75 | 1.15 / 0.14 |
| PhiUSIIL / Decision tree | 99.84 / 99.72 | 75.46 / 98.02 | 0.12 / 0.48 | 85.11 / 99.32 | 0.09 / 0.22 |
| PhiUSIIL / Random forest | 99.94 / 99.93 | 91.74 / 99.33 | 0.00 / 0.08 | 91.31 / 99.51 | 0.01 / 0.26 |

### 6.7 What the pattern says

- **The two scenarios are not equal.** On Phishing Websites, hiding random values cost 19 to 22 recall points but hiding the page cost 4 to 8. Its strongest signals (such as `SSLfinal_State`) are not page features, so they survive a page failure. Random loss can hit them.
- **The dataset matters.** PhiUSIIL's strongest signals are mostly page features, and the tree there suffered most when the page was hidden.
- **The model matters.** Tree-based models lost the most and gained the most. Logistic regression lost little on PhiUSIIL.
- **The trade-off is real.** The tree and the forest had a higher false-positive rate with masked training in all 12 of their comparisons each. Logistic regression's false-positive rate held or fell in 5 of 12 (all on PhiUSIIL).
- **Why we think masked training helps.** The standard model leans on the strongest features. When those are blanked and filled with an average, it is misled. In masked training it practises with those features absent and learns to use the others. We did not run an ablation to prove this mechanism, so it is our explanation of the pattern, not a tested claim.

---

## 7. What our choices achieve

- **Fewer phishing sites slip through when information is missing.** The PhiUSIIL decision tree standard model missed about 24.5 of every 100 phishing sites with 30% of values hidden. After masked training it missed about 2. On the 20,189 phishing rows in the PhiUSIIL test set, that is roughly 4,950 missed versus roughly 400.
- **It is cheap.** No new data, no new model type and no extra prediction cost. Only the training data changes: some training rows are hidden before the usual pipeline runs.
- **The cost is visible and can be chosen.** We report false alarms next to recall, so a team can decide whether the extra alerts are worth the extra catches, for example when the alerts go to a human reviewer.
- **The comparison can be trusted.** Group-aware splitting, fits inside cross-validation, identical masks for both versions, fixed seeds and automated tests mean the difference we measure is the effect of masked training and not an artefact of leakage or luck.
- **The advice depends on the situation.** Masked training is clearly worth it for tree-based models on PhiUSIIL and for recall-critical settings. For logistic regression on PhiUSIIL page-block missingness it brought nothing (recall 99.83% to 99.75%), so we would not add it there.

---

## 8. Who did what

Each member's own account is in [submissions/](submissions/): `26K-8028` (Khalil) and `26K-8042` (Huzaifa), each as `.md` and `.pdf`.

### Khalil (26K-8028): data, tests and documentation

Khalil built the data foundation for the whole pipeline: which data is used, how it is loaded and cleaned, which columns the models may see, how repeated rows are grouped, how the code is tested and how the work is documented.

| Step | What | Why | How |
|---|---|---|---|
| 2. Datasets | Added both original datasets and their attribution (`data/raw/`). | Anyone can reproduce the work offline, and the CC BY 4.0 licence requires credit. | Unmodified UCI files; SHA-256 values recorded; citations. |
| 3. Loader and audit | Turned each raw file into a clean benchmark (`data.py`, `docs/feature_policy.md`). | The two datasets use opposite labels, contain duplicates and include columns that would let a model memorise sites. | Custom ARFF reader; phishing = 1; identifier and proxy columns removed; page-feature lists; union-find groups; audit counts. |
| 7. Tests | Wrote the nine tests (`tests/test_study.py`). | A silent bug, such as a flipped label or a leaked group, would invalidate every result. | Checks for dataset sizes, exclusions, group split, transitive grouping, masking exactness, clean passthrough and metric denominators. |
| 10. Documentation | Wrote this README and checked its numbers. | The README is the project report. | All 60 numbers in the comparison table compared against `results/summary.csv`. |
| Presentation | Slides 1 to 4: problem, datasets, methodology. | | |

### Huzaifa (26K-8042): experimentation engine

Huzaifa built the experimentation engine for the whole pipeline: how the data is split, how missing features are simulated, which models are trained, how they are scored, and how the results and charts are produced.

| Step | What | Why | How |
|---|---|---|---|
| 4. Split and masking | Built the train/test split and the two ways of hiding features (`split.py`, `masking.py`). | A copy of a training row in the test set inflates the score, and features go missing in two different ways, so both are tested. | Grouped stratified holdout with an overlap check; exact random and page-block masks; the mixed masked-training set. |
| 5. Models | Built the three classifiers (`models.py`). | Three different ways of using features show whether a weakness belongs to one method or to the missing data. | Pipelines with the fill, encode and scale rules; small tuning grids. |
| 6. Metrics and runner | Scored the models and ran the experiment (`metrics.py`, `run.py`). | Recall and false-positive rate expose the two mistakes that matter, and both versions must differ only in training data. | Confusion-count metrics; grouped cross-validation; standard and masked models; 228 scored evaluations; `--quick` mode. |
| 8. Reporting | Produced the exploratory table and the charts (`report.py`). | A trade-off can be judged from a chart, not from 228 rows, and exploring training rows only avoids leakage. | Training-only correlation table; two 3 x 4 robustness grids; three README charts. |
| 9. Results | Produced and checked the full results (`results/`). | Every claim should be traceable to a file that anyone can re-create. | Full runs written to CSV, JSON and PNG, with confusion counts checked against test-set sizes. |
| Presentation | Slides 5 to 8: results, trade-offs, limits. | | |

---

## 9. Impact, what we achieved, and what we will do next

### 9.1 What we achieved

- A reproducible, tested pipeline that measures how three standard phishing classifiers degrade under two kinds of missing information on two datasets, with a leakage-safe split.
- A quantified answer to our three questions: the loss can be large (up to 24 recall points at 30% missingness), it depends on the model, the dataset and the kind of missingness, and training on incomplete rows recovers much of it (recall up in 34 of 36 comparisons) at a measurable cost in false alarms.
- Open code, data, audit, results and charts that anyone can re-run.

### 9.2 What impact it has, honestly

This is a controlled study on two public benchmarks, not a deployed system. Its impact is **evidence and a method**: it shows that a detector that looks excellent on complete data can fail quietly when features are missing, and that a small training change can reduce that failure, with the false-alarm trade-off stated. Simulated missingness does not capture every real collection failure, and benchmark scores alone do not show that a detector is ready for production.

### 9.3 How we achieved it

By holding everything else constant: the same splits, the same tuned settings, the same masks, the same test rows. Only the training data of the "masked" version differs. Every step is seeded and covered by tests, so the comparison can be reproduced and checked.

### 9.4 What we will do next

These are planned, not done:

1. **Wider tuning grids.** In every case the best setting sat at the upper edge of our small grid (`C` = 1.0, depth 14), so a wider search may find better models.
2. **More splits.** Repeat with several holdout folds, not one, to measure how much the results depend on the split.
3. **Tune the masked-training recipe.** Our 25/25/50 mix was a first choice. We will test other proportions, and test whether adding "this value was missing" indicator columns helps the model tell a real value from a filled one.
4. **Reduce the false-alarm price.** Study the decision threshold and precision-recall curves to see whether the recall gain can be kept with fewer false alarms, and evaluate with explicit costs for a miss and a false alarm.
5. **Add gradient-boosting models** and compare their own missing-value handling against masked training.
6. **More realistic missingness.** Use patterns taken from real fetch failures, and a time-ordered split to test drift.
7. **Better grouping for PhiUSIIL.** Link related subdomains, not only exact domain names.

---

## 10. Limitations

- Results come from **one held-out split** per dataset and three mask draws per setting.
- The masks imitate two ways information can go missing; real failures can be messier.
- The models use the default 0.5 decision threshold, and the masked-training mix and tuning grids were not tuned further.
- Missing values are filled with a median or most frequent value, and the models are not told which values were filled.
- Phishing Websites has repeated patterns and conflicting labels, and its groups use feature patterns alone because it has no domain column. PhiUSIIL may contain related subdomains that have different exact domain names.
- The [feature notes](docs/feature_policy.md) list the fields excluded from training.

---

## 11. Run it locally

Use Python 3.11 or later. From the repository root:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v          # 9 tests, about 75 seconds
python data.py                                   # dataset audit
python run.py --quick --output smoke_results     # small smoke run, about 1.5 minutes
python run.py                                    # full experiment (writes results/)
python report.py                                 # charts and training EDA
```

The code reads the copies under `data/raw` offline. Raw URLs, domains and titles are excluded from model inputs.

### Repository layout

| Path | Contents |
|---|---|
| `data.py`, `split.py`, `masking.py`, `models.py`, `metrics.py`, `run.py`, `report.py` | The experiment code |
| `tests/test_study.py` | The nine tests |
| `data/raw/` | The two original UCI datasets |
| `results/` | Audit, model settings, scores, summaries, training EDA and charts |
| `docs/feature_policy.md` | Exclusions and split rules |
| `submissions/` | Each member's contribution document (`.md` and `.pdf`) |
| `contributions/` | Presenter guide and slides |

### Submission-day presentation

- [Editable PowerPoint presentation](contributions/Phishing_Project_Submission_Presentation.pptx)
- [PDF backup](contributions/Phishing_Project_Submission_Presentation.pdf)
- [English-first presentation script with Roman Urdu phrases](contributions/Phishing_Project_Presentation_Script.md)

The 13-slide presentation covers the problem, objectives, methodology, workflow,
tools, implementation, results, evaluation, limitations, conclusion and future work,
with a title and thank-you slide. It includes both group members, cybersecurity-themed
diagrams, and charts based on the saved full-run results. Speaker notes provide
explanations, source references and a suggested presenter split.

Open the PowerPoint in Slide Show mode for the 0.65-second fade transitions.
Slides advance on click, not automatically. The PDF is a static backup; it does not
include transitions or speaker notes. The earlier presentation and presenter guide
are retained unchanged.

### Result files

- [Dataset audit](results/audit.json), [training-only EDA](results/training_eda.csv) and [feature exclusions](docs/feature_policy.md).
- [Selected settings and cross-validation F1](results/model_settings.json).
- [Per-mask metrics and confusion counts](results/scores.csv), [means and mask-draw standard deviations](results/summary.csv).
- Full curves across all missingness levels for [Phishing Websites](results/websites_robustness.png) and [PhiUSIIL](results/phiusiil_robustness.png).

---

## 12. References and dataset sources

**Datasets.** Both files are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- **Training Dataset.arff**: Mohammad, R. and McCluskey, L. (2012), *Phishing Websites*. UCI Machine Learning Repository, [dataset 327](https://archive.ics.uci.edu/dataset/327/phishing+websites), [DOI](https://doi.org/10.24432/C51W2X).
- **PhiUSIIL_Phishing_URL_Dataset.csv**: Prasad, A. and Chandra, S. (2024), *PhiUSIIL Phishing URL (Website)*. UCI Machine Learning Repository, [dataset 967](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset), [paper DOI](https://doi.org/10.1016/j.cose.2023.103545).

**Statistics used in section 1.2** (reported by the original publishers; please check the current figures at the source before relying on them):

- FBI Internet Crime Complaint Center (IC3), *2024 Internet Crime Report*, as reported by [Axios](https://axios.com/2025/04/23/fbi-internet-crime-loss-record-high-2024) and [SecurityWeek](https://www.securityweek.com/fbi-cybercrime-losses-surpassed-16-6-billion-in-2024/): phishing/spoofing the most reported crime type (more than 193,000 complaints) and $16.6 billion in total reported losses across all internet crime.
- Anti-Phishing Working Group, [Phishing Activity Trends Reports](https://apwg.org/trendsreports/): quarterly phishing attack counts for 2025.
