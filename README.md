# AI Resume Evaluation & Candidate Ranking System (Improved)

A Python + Streamlit prototype for screening PDF/DOCX resumes against **predefined role skills**, ranking candidates with transparent scores, and **experimentally learning suitability labels from independently reviewer-labelled data**.

## What the application really does

1. A recruiter signs in and uploads PDF/DOCX resumes.
2. Text is extracted using `pdfplumber` / `python-docx`, cleaned, and common skill aliases normalized.
3. Job role is selected or detected by skill overlap against role definitions in **one** source: `config.py` (10 roles).
4. Regex matches explicit skills; missing skills are reported.
5. ATS compatibility is `(matched skills / required skills) * 100`.
6. TF-IDF + cosine similarity compares cleaned resume text against the predefined job-role *skill string* (not a free-form job description).
7. Candidates are ranked by: `min(100, 0.7 * ATS + 0.2 * similarity + bonus)` where bonus is 10 for ATS >= 60, otherwise 5.
8. Suitability classification uses an independently evaluated Logistic Regression **only if it exceeds the rule baseline on held-out macro-F1 without losing Selected recall**. Otherwise the clearly labelled rule baseline is used.

**A ranking score is NOT the ML probability.** Class probabilities, if displayed, are labelled **uncalibrated**. A model's probability is not an accuracy measurement.

## Quickstart

Python 3.10 or 3.11 is recommended with these pinned legacy dependencies.

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The app creates a local SQLite demo database when first launched. Demo authentication uses seeded accounts. **Do not deploy this unchanged on the public Internet:** some older authentication functions still use weak or plain-text password handling. Protect the database, replace demo credentials and harden authentication before production. (The present focus is the evaluation and ML pipeline.)

## Train Logistic Regression with *real* labels

This ZIP deliberately contains **NO personal resumes, user database, virtual environment, Git history, fabricated accuracy metrics, or pseudo-recruiter-labelled dataset**.

1. Run Resume Analysis and evaluate candidates. Use the **Download CSV for independent recruiter labelling** control to collect the feature values. For a rigorous labelling process, a recruiter should assess the original resumes *before seeing the ATS/similarity scores or the system's decisions*.
2. Recruiters provide `Selected`, `Moderate`, or `Needs Improvement` *independently*. Do **not** derive the labels from the old 40/50 suitability thresholds or from this application's ranking.
3. Prepare one CSV with these columns:

   | resume_id | role | compatibility | similarity | label |
   |---|---|---:|---:|---|
   | unique_candidate_001 | Python Developer | 75.5 | 53.1 | Selected |

   **The row above is an illustrative format example only, not a claimed assessment.** `resume_id` should be a unique non-identifying identifier; do not upload unneeded names or contact details. The `role` column is metadata only; the ML model uses **two** numerical features.

4. For model evaluation, supply **at least 60 independent examples**, with **at least 12 in each of the three classes**. These are minimum software safeguards, not a guarantee of statistically reliable performance.
5. Sign in as the demo administrator, open **ML Evaluation**, upload the labelled CSV, confirm its independent origin, then select **Train, compare and evaluate**.
6. The system uses a stratified **80/20 train/test split**. Hyperparameter search with 3-fold cross-validation runs **only on the training partition**. It computes held-out accuracy, macro-F1, per-class metrics, and confusion matrices for both Logistic Regression and the exact same existing rules.
7. The trained model is saved locally under `models/`. **ML inference automatically becomes active only when its held-out macro-F1 exceeds the rule baseline and Selected recall is not lower.** Otherwise, rules remain active, and the experiment's metrics are still available in the ML Evaluation page.
8. Re-run Resume Analysis after a successful new training session to refresh previously displayed classifications.

> A single test split on 60+ examples is only a starting point, NOT evidence of robust real-world hiring validity. Repeated independent evaluation, class/role-level checks, bias analyses, privacy assessments, and larger reviewer-labelled datasets are required. Never report test metrics from synthetic software tests as actual recruiter-labelled accuracy.

### Where the logic lives

| File | Responsibility |
|---|---|
| `app.py` | Streamlit navigation and demo account initialization |
| `config.py` | Centralized predefined role skills |
| `views/resume_analysis.py` | Text extraction, role detection, skills, ATS, TF-IDF and ranking |
| `modules/ats_evaluator.py` | Shared scoring and suitability prediction wrapper |
| `modules/ml_pipeline.py` | Label validation, training, cross-validation, rule baseline, held-out metrics, persisted model, guarded inference |
| `views/ml_lab.py` | Admin-facing training and model evaluation interface |
| `views/dashboard.py` | Results and ranking |
| `views/reports.py` | Charts and exports |
| `tests/test_pipeline.py` | Software tests, including a clearly labelled synthetic-only training test |

## Running tests

```bash
python -m unittest discover -s tests -v
```

Test data in `tests/` is **synthetic**, used only to check program behavior. Its measured metrics must never be used as claims about suitability prediction on actual resumes.

## Honest technical limitations

- Currently predefined role-skill lists, not complete recruiter-supplied job descriptions.
- Regex and word-level TF-IDF are lexical techniques; they do not verify experience or understand all synonyms/context.
- Scanned PDFs without an OCR layer may not extract correctly.
- Rankings across **different roles** are not directly comparable.
- Real-world validity/fairness cannot be established without independent human review. Higher F1 on a single small test set does not guarantee a better hiring system.
- Demo authentication, security and personally identifying information handling need further hardening for production; *uploaded resumes are no longer automatically written to disk by the active analysis page.*
- There is **no pretrained real-data Logistic Regression model included**. Until genuinely reviewer-labelled data is provided and passes evaluation, predictions remain clearly labelled as rule based.

## Original source preservation

The user's uploaded original ZIP is not modified. This distribution is a **clean source-only ZIP**; recreate the environment with `requirements.txt` instead of distributing the original ~46k dependency files and private candidate documents.
