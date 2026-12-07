# Khalil (26K-8028): responsibilities

Project: Phishing Website Detection Using Incomplete Signals

Repo: https://github.com/Huzaifaaazhar/Detecting-Phishing-Websites

## Status
Datasets, loader, audit, tests and README are written and checked locally (9 tests pass). Commit by step, in the order below.

## Steps
Order: 2 Khalil, 3 Khalil, 4 Huzaifa, 5 Huzaifa, 6 Huzaifa, 7 Khalil, 8 Huzaifa, 9 Huzaifa, 10 Khalil.

| Step | Commit message | Files | Check, and record that you did it |
|---|---|---|---|
| 2 | Add original datasets | `data/raw/` | Both files are the unmodified UCI downloads. SHA-256: `Training Dataset.arff` = `3bcf93b1612306537ee2737751f1bac185b2a77886ab376644c3bf0c7f7cb3e6`, `PhiUSIIL_Phishing_URL_Dataset.csv` = `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6`. |
| 3 | Validate dataset schema and normalize labels | `data.py`, `docs/feature_policy.md` | Run `python data.py`. Explain the positive-class mapping, duplicate counts and excluded fields. |
| 7 | Add tests for data, masks and models | `tests/test_study.py` | Run the suite and record the test count (9). Explain one test that guards against leakage. |
| 10 | Finalize report and contribution template | `README.md`, `docs/contribution_template.md` | After step 9. Check the README numbers against `results/summary.csv` (60 of 60 table cells already matched). |

## Other duties
- Confirm the deadline with the instructor (no local file states one).
- Confirm the group-details Excel sheet from the proposal stage matches the current team.
- Collect both contribution documents from [`submissions/`](../../submissions/) (named by roll number, with the repo link, learning and challenges) and submit them as the course instructions require.
- Check the pushed repo: code, both datasets with attribution, README with working charts, results.
- Present slides 1-4 (about 3 min) and take Q&A on the datasets and methodology. Files: `../Phishing_Presenter_Guide.pdf`, `../Phishing_Robustness_Project.pptx`.
- Contribution document: [`submissions/26K-8028.md`](../../submissions/26K-8028.md) and `.pdf`. Run the checks in its section 5, then edit it so every sentence is true for you, in your own words, including the challenges. Regenerate the PDF if you change the text.

## Open item shared with Huzaifa
The project rules ask for groups of 3 to 5. Tell the instructor the team is two.
