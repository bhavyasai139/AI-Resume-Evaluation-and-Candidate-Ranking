# Changes in this revised source-only project

- Added `modules/ml_pipeline.py`: independent-label validation, stratified holdout, training-only CV/hyperparameter search, metrics, confusion matrix, rule baseline comparison and guarded ML inference.
- Added admin `views/ml_lab.py` with a CSV template and explicit label-origin confirmation.
- No longer trains Logistic Regression automatically on 13 hard-coded examples at import. Those examples have been removed from `config.py`.
- Preserved explainable suitability rules as a fallback; model is deployed only with a measured held-out improvement on macro-F1 while maintaining Selected recall.
- Removed invented confidence percentages; optionally shows an explicitly uncalibrated Logistic Regression class probability instead.
- Reused shared `config.py` roles/skills and `ats_evaluator` scoring rather than duplicate active-page values. The active page now supports 10 roles instead of 8, and job-role requirements may differ from the old version.
- Unified ATS status categories, and clarified ranking vs classification and cross-role ranking limitations.
- Candidate uploads are evaluated in memory instead of saved automatically to `data/uploads`.
- Added optional labelling CSV download, source transparency on dashboard/reports, and an admin ML Evaluation page.
- Removed runtime NLTK downloads; fixed admin navigation to use authenticated user identity instead of editable profile display name.
- Added tests and honest README/interview notes.
- Did not include original candidate PDFs, user DB, full virtual environment, Git history, or a purported real-world accuracy figure.

**Not addressed in this ML-focused revision:** full production authentication hardening, OCR, a robust labelled recruiter dataset, class probability calibration, and extensive external fairness testing.
