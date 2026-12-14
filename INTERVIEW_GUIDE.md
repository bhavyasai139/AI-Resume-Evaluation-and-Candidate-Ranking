# Interview Guide — Explain the Improved Project Precisely

**Current default behavior until independent labels are provided:**
"This Python/Streamlit project extracts resume text, normalizes skills, calculates ATS compatibility and TF-IDF cosine similarity, and ranks candidates using a transparent weighted score. Suitability labels currently use an explainable rule-based baseline. I implemented a supervised Logistic Regression training and evaluation workflow that can replace the baseline if independently recruiter-labelled data demonstrate better held-out results."

**After genuinely recruiter-labelled training succeeds and ML is active (verify on the ML Evaluation page):**
"I trained Logistic Regression using two numerical inputs (ATS score and TF-IDF similarity) and three recruiter-labelled target classes. I held back 20% of examples for independent evaluation, tuned only on the training data, compared macro-F1, Selected recall, accuracy, and confusion matrices against the rule-based baseline, and integrated the model only when it satisfied the deployment criteria."

### Formulas

- ATS: `matched_required_skills / total_required_skills × 100`.
- TF-IDF: terms weighted by frequency and inverse document frequency; Scikit-learn uses `TfidfVectorizer`.
- Cosine similarity: `dot(A,B) / (||A||*||B||)`; result ×100 for display.
- Ranking: `min(100, 0.7*ATS + 0.2*similarity + (10 if ATS >=60 else 5))`.
- Rule-based suitability (comparison baseline only): `combined = 0.7*ATS + 0.3*similarity`. >=50 Selected, >=40 Moderate, otherwise Needs Improvement.

### Example

ATS=80 and TF-IDF similarity=70:
- Ranking = 56+14+10=80.
- Rule suitability = 56+21=77 → Selected (if baseline in use).
- The ML model may make a *different* classification, because it learns from recruiter-labelled data rather than these thresholds.
- Probabilities from Logistic Regression are not automatically calibrated, and are **not** classification accuracy.

### What about "accuracy"?

- Software functional tests validate calculations and pipeline behavior.
- Predictive accuracy, F1, recall, and class-specific errors require **real independent human labels** and a held-out test set.
- No real labelled CSV was included in the user's original ZIP, so **do not claim a validated accuracy number** until such an evaluation has been performed.
- Avoid inventing new labels from the scoring rules; doing so would teach the model to imitate those rules.
- The ML Lab reports held-out results if a legitimate training experiment has been performed.

### Hard follow-up

**Why Logistic Regression?** "Two numerical features, three classes, simple coefficients, interpretable and a reasonable baseline."

**Why not directly replace rules?** "A trained model is not automatically reliable. I compare it with the rules on unseen data and deploy only when it shows better macro-F1 without a drop in recall of suitable candidates."

**Does ML rank candidates?** "Not currently. The weighted final score ranks candidates; Logistic Regression is for suitability classification. Improving the ranking would require separate ranking evaluation."

**What's still missing?** "Sufficient real reviewer-labelled cases, external validation, model calibration, role-level fairness checks, plus authentication and privacy hardening for production."

**Don't claim:** 90/95/98% accuracy unless real metrics are present; that the original 13 examples were real resumes; that a rule-derived display probability is model confidence; or that the software makes actual hiring decisions.
