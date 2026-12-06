# Huzaifa (26K-8042): responsibilities

Repo: https://github.com/Huzaifaaazhar/Detecting-Phishing-Websites

## Status
Code, results, charts, README and slides are written and checked locally (9 tests pass). Commit by step, in the order below.

## Steps
Order: 1 Huzaifa, 2 Khalil, 3 Khalil, 4 Huzaifa, 5 Huzaifa, 6 Huzaifa, 7 Khalil, 8 Huzaifa, 9 Huzaifa, 10 Khalil.

| Step | Commit message | Files | Check, and record that you did it |
|---|---|---|---|
| 1 | Set up project layout and dependencies | `.gitignore`, `.gitattributes`, `requirements.txt` | A fresh clone installs with `pip install -r requirements.txt`. |
| 4 | Add grouped holdouts and controlled masking | `split.py`, `masking.py` | No group overlap. Explain 30% of cells vs 30% of rows. |
| 5 | Add three classifier pipelines | `models.py` | Preprocessing is fit per fold. The two imputation rules. Why only logistic regression is scaled. |
| 6 | Add tuning, metrics and the experiment runner | `metrics.py`, `run.py` | Quick run on both datasets. Confusion totals add up. Phishing is the positive class. |
| 8 | Add training EDA and robustness reporting | `report.py` | Figures regenerate. Mask units, metric labels and legends are right. |
| 9 | Add full benchmark outputs and charts | `results/` | Clean vs stressed results for one model per dataset. Explain one recall vs false-alarm trade-off. |

## Other duties
- Repo owner: give Khalil push access (Settings, Collaborators) if he commits his own steps. Submit the repo link to the instructor.
- Present slides 5-8 (about 4 min) and take Q&A on charts, trade-offs and limitations. Files: `../Phishing_Presenter_Guide.pdf`, `../Phishing_Robustness_Project.pptx`.
- Once everything is pushed, check from a fresh clone: `pip install -r requirements.txt`, `python -m unittest discover -s tests -v`, `python run.py --quick --output smoke_results`. Do not rerun the full experiment.
- Contribution document: [`submissions/26K-8042.md`](../../submissions/26K-8042.md) and `.pdf`. Run the checks in its section 5, then edit it so every sentence is true for you, in your own words, including the challenges. Regenerate the PDF if you change the text.

## Open item shared with Khalil
The project rules ask for groups of 3 to 5. Tell the instructor the team is two.
