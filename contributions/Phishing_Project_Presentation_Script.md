# Presentation Script: Phishing Website Detection Using Incomplete Signals

**Speaking style:** Mostly English, with a few conversational Roman Urdu phrases  
**Target time:** 8–9 minutes, excluding Q&A  
**Muhammad Khalil Ashraf:** Slides 1–6 · **Huzaifa Azhar:** Slides 7–12 · **Both:** Slide 13

Follow the [13-slide PowerPoint](Phishing_Project_Submission_Presentation.pptx). Text in brackets is a cue, not something to read aloud. Roman Urdu is intentionally used only for occasional connecting phrases; keep the technical explanations in English.

## Muhammad Khalil Ashraf — Slides 1–6

### Slide 1 — Project Title

Assalam-o-Alaikum, Sir. My name is **Muhammad Khalil Ashraf**, and with me is my group member **Huzaifa Azhar**. Our project is **Phishing Website Detection Using Incomplete Signals**.

We begin with a simple question: **agar kisi website ka URL available ho, lekin page load na ho, to kya phishing detector phir bhi sahi work karega?** Today, we’ll show how missing information changes a model’s performance, and whether training it on incomplete examples can help.

### Slide 2 — Problem Statement

Phishing websites imitate trusted services to trick people into sharing their login details. A detector can use clues from the URL, such as its length, and clues from the page itself, such as login forms. But if the page times out, those page-level clues are unavailable.

[Point to the two recall numbers.] Here’s one example. On complete data, the standard decision tree detected almost all phishing examples. When we randomly hid 30 percent of its feature values, recall dropped to about 75 percent. **Yani complete data par strong result ka matlab yeh nahi ke missing data par bhi performance strong hogi.**

### Slide 3 — Project Objectives

We had three main objectives: measure the effect of missing information, see if training on incomplete examples improves detection, and check whether that improvement also causes more legitimate websites to be flagged.

We used two public UCI datasets: **Phishing Websites** and **PhiUSIIL**. They have different features, so we evaluated them separately. Neither dataset originally had missing values; missingness was simulated as part of our experiments.

### Slide 4 — Proposed Methodology

First, we standardized both datasets so that phishing always means label one. We also grouped duplicate feature patterns to stop matching examples from appearing in both the training and test sets.

[Point to the 50/25/25 bar.] The standard model was trained on complete examples. For masked training, we kept half the training rows complete. In one quarter, we hid some individual feature values; in another quarter, we hid all page features.

For testing, we tried two scenarios: randomly hiding individual cells, and hiding all page features for selected rows. We tested both at 10, 20, and 30 percent, with three different mask draws at each level. **Aur fair comparison ke liye dono model versions ko exactly same test masks mile.**

### Slide 5 — System Architecture / Workflow

[Trace the diagram from the top row to the two branches.] This is an offline pipeline. First, the CSV and ARFF datasets are loaded and audited. Next, we create a grouped train-test split.

We select the standard model’s settings using training data only, then reuse those same settings for the masked model. The test data is kept separate until evaluation. Finally, we compare both models’ predictions and produce the metrics and charts. **Yani test set ko training ya model selection mein use nahi kiya.**

### Slide 6 — Tools & Technologies

We used Python with pandas for loading and summarizing data, NumPy for masking and calculations, and scikit-learn for model pipelines and grouped cross-validation. Matplotlib produced the charts, and GitHub stores the project code and results.

All **nine automated tests passed**. They check things like train-test group separation and whether feature masks hide the expected values.

**Handoff:** Now Huzaifa will explain how we implemented the models and what results we found.

## Huzaifa Azhar — Slides 7–12

### Slide 7 — Implementation

Thank you, Khalil. We compared three classifiers: **logistic regression**, our linear baseline; a **decision tree**, which uses rules; and a **random forest**, which combines 32 trees.

The model pipeline fills missing numeric values with the median and categorical values with the most frequent category. It one-hot encodes categories and scales numeric features only for logistic regression. The preprocessing is fitted within the training pipeline, so test data does not influence it.

### Slide 8 — Results & Findings

[Point to the decision-tree bars on the right.] Coral shows standard training and green shows masked training. Our clearest improvement was on the PhiUSIIL decision tree. With 30 percent of individual feature values hidden, recall increased from **75.46 percent to 98.02 percent**. Recall tells us what share of all phishing examples the model detects.

That’s a gain of **22.56 percentage points**. Across both datasets, all three models, both missing-data scenarios, and all three missingness levels, recall improved in **34 out of 36 comparisons**. F1, which combines precision and recall, improved in **30 out of 36**. **Lekin, as we’ll see on the next slide, higher recall can also come with a cost.**

### Slide 9 — Performance Evaluation

[Point to the middle chart, then move to the right.] First, for the PhiUSIIL random forest, hiding all page features on 30 percent of test rows increased recall from **91.31 to 99.51 percent**.

But there was a trade-off. On the Phishing Websites dataset, with 30 percent of feature values randomly hidden, the standard random forest’s false-positive rate was **2.71 percent**. With masked training, it was **4.82 percent**. That is roughly **27 versus 48 false flags per 1,000 legitimate examples**. The model’s F1 score on complete data also dropped slightly. **Is liye sirf accuracy dekh kar nahi, false alarms aur missed phishing dono dekh kar decision lena chahiye.**

### Slide 10 — Challenges & Limitations

One challenge was that the datasets contained duplicate feature patterns, and some patterns had conflicting labels. We grouped related examples together to reduce the chance of duplicates leaking across the training and test split.

There are also limitations. We used one held-out split for each dataset, and simulated missing data rather than measuring real website failures. We didn’t deploy or test a live website detector. **Is liye these results are evidence from controlled benchmarks, not a guarantee of production performance.**

### Slide 11 — Conclusion

Our main takeaway is: **if features might be missing in real use, then evaluation should test missing features too.**

Masked training improved recall in 34 out of 36 comparisons. However, only **three comparisons** improved recall without increasing the false-positive rate. So masked training is useful in many cases, but it is not automatically the best choice every time. **The right choice depends on which mistake is more costly: missing phishing or flagging a legitimate site.**

### Slide 12 — Future Work

As future work, we’d tune the decision threshold and look for ways to keep the recall improvement while reducing false alarms. We’d also repeat the experiments with multiple splits and time-based testing to see how stable the results are.

Other useful next steps include testing real page-fetch failures and comparing gradient-boosting models. **Yeh proposed next steps hain; we haven’t run these experiments yet.**

## Both — Slide 13: Thank You

**Huzaifa:** To summarize, training on incomplete examples helped catch more phishing in our experiments, but it can also increase false alarms.

**Khalil:** Thank you, Sir, for your time. **Agar aap ka koi sawal hai, we’d be happy to answer.**

## Quick Q&A Practice

| Likely question | Suggested answer |
| --- | --- |
| **Why not report accuracy alone?** | **Huzaifa:** Accuracy gives an overall score. Recall tells us how much phishing we detected, while the false-positive rate tells us how often legitimate sites were flagged. Both types of mistakes matter. |
| **What’s the difference between random and page-block masking?** | **Khalil:** Random masking hides scattered individual feature values. Page-block masking hides all page-related features for selected rows. So, 30 percent of cells and 30 percent of rows don’t mean the same thing. |
| **Why use a grouped split?** | **Khalil:** If duplicate feature patterns appear in both training and test data, the score can be artificially high. Grouping keeps matching patterns, and exact PhiUSIIL domains, on the same side. |
| **Was masked training always better?** | **Huzaifa:** No. Recall improved in 34 out of 36 comparisons, but it improved without increasing the false-positive rate in only three. |
| **Is this a live phishing detector?** | **Either:** No, it’s an offline benchmark study. Before considering live deployment, we’d need to validate with real fetch failures and recent data. |
| **What did each group member contribute?** | **Khalil:** I worked on the datasets, data audit, feature policy, tests, and documentation. **Huzaifa:** I worked on the split, masking, models, experiment runner, metrics, and reporting. |
