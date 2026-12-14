"""Automated software checks using synthetic data only.

These tests do NOT measure the system's real-world predictive accuracy.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from modules.ml_pipeline import (
    rule_class, train_and_evaluate, validate_labelled_data,
    read_report, predict_suitability,
)
from modules.ats_evaluator import (
    calculate_ats_score, calculate_final_score, predict_candidate,
)


class CoreChecks(unittest.TestCase):
    def test_ats_and_ranking_formula(self):
        self.assertEqual(calculate_ats_score(["python", "sql"], ["python", "sql", "git"]), 66.67)
        self.assertEqual(calculate_final_score(80, 70), 80.0)
        self.assertEqual(calculate_ats_score([], []), 0.0)

    def test_tfidf_role_comparison_and_skill_normalization(self):
        from modules.ats_evaluator import calculate_tfidf_similarity
        from modules.nlp_processor import normalize_skill, clean_text
        self.assertEqual(normalize_skill("sklearn"), "scikit-learn")
        self.assertEqual(clean_text("  PYTHON!!  SQL   "), "python sql")
        score = calculate_tfidf_similarity(
            "Python Django Flask SQL Git machine learning", "Python Developer"
        )
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 100)

    def test_baseline_boundaries(self):
        self.assertEqual(rule_class(80, 70), 2)
        self.assertEqual(rule_class(40, 40), 1)
        self.assertEqual(rule_class(30, 30), 0)
        self.assertEqual(predict_candidate(30, 30)["label"], "Needs Improvement")

    def test_require_independent_labels(self):
        data = pd.DataFrame({
            "compatibility": [30], "similarity": [20], "label": [0]})
        with self.assertRaises(ValueError):
            train_and_evaluate(data, independent_labels_confirmed=False)
        with self.assertRaises(ValueError):
            validate_labelled_data(data)

    def test_reject_duplicate_resume_id(self):
        table = pd.DataFrame({
            "resume_id": ["same", "same"],
            "compatibility": [20, 30],
            "similarity": [50, 50],
            "label": [0, 1],
        })
        with self.assertRaises(ValueError):
            validate_labelled_data(table)

    def test_train_compare_and_ml_inference_with_synthetic_examples(self):
        rng = np.random.default_rng(7)
        rows = []
        # Artificial clusters deliberately not based on existing ATS rules.
        # This checks the software flow only. Do not report these metrics as
        # actual recruiter-labelled accuracy in an interview.
        for label, ats, sim in [(0, 70, 10), (1, 25, 60), (2, 80, 80)]:
            for i in range(30):
                rows.append({
                    "resume_id": f"synthetic_{label}_{i}",
                    "compatibility": float(np.clip(ats + rng.normal(0, 3), 0, 100)),
                    "similarity": float(np.clip(sim + rng.normal(0, 3), 0, 100)),
                    "label": label,
                })
        data = pd.DataFrame(rows)
        with tempfile.TemporaryDirectory() as d:
            model_file = Path(d) / "test_model.joblib"
            report_file = Path(d) / "test_report.json"
            report = train_and_evaluate(
                data,
                independent_labels_confirmed=True,
                model_file=model_file, report_file=report_file,
            )
            self.assertEqual(report["total_rows"], 90)
            self.assertEqual(report["test_rows"], 18)
            self.assertTrue(model_file.exists())
            self.assertEqual(read_report(report_file)["total_rows"], 90)
            self.assertIn(report["status"], ["ML deployed", "Rule baseline retained"])
            prediction = predict_suitability(
                80, 80, model_file=model_file, report_file=report_file
            )
            self.assertIn(prediction["index"], (0, 1, 2))
            self.assertIn(prediction["source"], (
                "Rule-based baseline",
                "Logistic Regression (held-out evaluation)",
            ))


if __name__ == "__main__":
    unittest.main()
