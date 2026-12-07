# Feature and split notes

Project: Phishing Website Detection Using Incomplete Signals

| Benchmark | Positive label in raw data | Exclusions | Holdout groups |
|---|---|---|---|
| UCI Phishing Websites | `Result=-1` | `Statistical_report`, a potential reputation or blacklist proxy | Identical retained predictors |
| PhiUSIIL | `label=0` | `FILENAME`, `URL`, `Domain`, `Title`, `TLDLegitimateProb`, `URLSimilarityIndex`, `URLCharProb` | Exact normalized domain linked with identical retained predictors |

PhiUSIIL's three derived scores are excluded conservatively because their benchmark-time construction cannot be independently recreated onsite. This does not assert that all three were derived using held-out labels. URL and domain characteristics such as length, literal counts and HTTPS indicators remain. The page blocks are declared in `data.py`. For the older benchmark, some page-behavior indicators are grouped with the fields they describe.

The model consumes nominal encodings for the older benchmark. The reporting script makes separate dummy indicators for training-only exploratory correlations. For the newer data, it reports correlations for numerical predictors and omits the categorical TLD. Correlation is descriptive and does not drive selection.
