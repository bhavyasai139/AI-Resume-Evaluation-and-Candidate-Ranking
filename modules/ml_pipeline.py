"""Labelled-data training, fair evaluation, and optional model deployment.

No invented recruiter labels: live predictions use the explainable rule baseline
until a user supplies independent labels and the trained model beats that baseline.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    f1_score, recall_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from config import PREDICTION_LABELS, PREDICTION_COLORS

ROOT = Path(__file__).resolve().parents[1]
MODEL_FILE = ROOT / "models" / "suitability_lr.joblib"
REPORT_FILE = ROOT / "models" / "evaluation_report.json"
FEATURES = ("compatibility", "similarity")
CLASS_NAMES = PREDICTION_LABELS
CLASS_COLORS = PREDICTION_COLORS
MIN_ROWS = 60
MIN_PER_CLASS = 12


def rule_class(compatibility: float, similarity: float) -> int:
    """Preserved, explainable baseline; not ML inference."""
    combined = 0.7 * float(compatibility) + 0.3 * float(similarity)
    return 2 if combined >= 50 else 1 if combined >= 40 else 0


def validate_labelled_data(data: pd.DataFrame) -> pd.DataFrame:
    """Validate a recruiter-labelled input table before any training."""
    if not isinstance(data, pd.DataFrame):
        raise ValueError("Expected a CSV table.")
    missing = set(FEATURES + ("label",)) - set(data.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    frame = data.copy()
    for feature in FEATURES:
        frame[feature] = pd.to_numeric(frame[feature], errors="coerce")
        if (not np.isfinite(frame[feature].to_numpy(dtype=float)).all()
                or not frame[feature].between(0, 100).all()):
            raise ValueError(f"{feature} must contain numbers between 0 and 100.")

    label_lookup = {
        "0": 0, "1": 1, "2": 2,
        "needs improvement": 0, "moderate": 1, "selected": 2
    }
    frame["label"] = frame["label"].astype(str).str.strip().str.lower().map(label_lookup)
    if frame["label"].isna().any():
        raise ValueError("Each label must be 0, 1, 2, Selected, Moderate or Needs Improvement.")
    frame["label"] = frame["label"].astype(int)

    if "resume_id" in frame.columns:
        ids = frame["resume_id"].astype(str).str.strip()
        if ids.eq("").any() or ids.duplicated().any():
            raise ValueError("resume_id must be nonempty and unique to prevent overlapping examples.")
    if len(frame) < MIN_ROWS:
        raise ValueError(f"At least {MIN_ROWS} independently labelled examples are required (received {len(frame)}).")
    counts = frame["label"].value_counts().to_dict()
    if any(counts.get(i, 0) < MIN_PER_CLASS for i in (0, 1, 2)):
        raise ValueError(f"Each of the three classes needs at least {MIN_PER_CLASS} independently labelled examples.")
    return frame


def score_predictions(y_true, y_pred) -> dict:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, labels=[0, 1, 2], average="macro", zero_division=0)), 4),
        "selected_recall": round(float(recall_score(y_true, y_pred, labels=[2], average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1, 2]).tolist(),
        "classification_report": classification_report(
            y_true, y_pred, labels=[0, 1, 2],
            target_names=[CLASS_NAMES[i] for i in (0, 1, 2)],
            output_dict=True, zero_division=0,
        ),
    }


def train_and_evaluate(
    raw_data: pd.DataFrame, *, independent_labels_confirmed: bool = False,
    model_file: Path | None = None, report_file: Path | None = None,
) -> dict:
    """Fit on training data; compare ML and rules on the *same held-out test set*.

    Labels must be provided by external human assessors, not by the rule baseline.
    Do not use the test set for tuning or repeatedly choosing hyperparameters.
    """
    if not independent_labels_confirmed:
        raise ValueError("Confirm that labels were assigned independently of the existing rules.")
    data = validate_labelled_data(raw_data)
    model_file = Path(model_file) if model_file else MODEL_FILE
    report_file = Path(report_file) if report_file else REPORT_FILE

    X = data[list(FEATURES)]
    y = data["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("logreg", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    # Hyperparameter search uses ONLY training rows.
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    search = GridSearchCV(
        pipeline,
        {"logreg__C": [0.1, 1.0, 10.0],
         "logreg__class_weight": [None, "balanced"]},
        cv=cv, scoring="f1_macro", refit=True, n_jobs=1,
    )
    search.fit(X_train, y_train)
    model_pred = search.predict(X_test)
    baseline_pred = np.array([
        rule_class(a, s)
        for a, s in X_test.loc[:, list(FEATURES)].itertuples(index=False, name=None)
    ], dtype=int)

    ml = score_predictions(y_test, model_pred)
    baseline = score_predictions(y_test, baseline_pred)
    # Conservative automatic release rule: improves macro-F1 without reducing
    # recall of Selected candidates on the held-out test sample.
    deploy = (
        ml["macro_f1"] > baseline["macro_f1"]
        and ml["selected_recall"] >= baseline["selected_recall"]
    )
    reason = (
        "ML exceeds rule baseline on macro-F1 without losing Selected recall."
        if deploy else
        "ML does not exceed the baseline while maintaining Selected recall; rules stay active."
    )
    report = {
        "status": "ML deployed" if deploy else "Rule baseline retained",
        "deployment_eligible": bool(deploy),
        "reason": reason,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "label_origin": "User-confirmed independent recruiter labels (not independently verified by software)",
        "features": list(FEATURES),
        "class_names": CLASS_NAMES,
        "total_rows": len(data),
        "training_rows": len(X_train),
        "test_rows": len(X_test),
        "class_counts": {str(k): int(v) for k, v in y.value_counts().sort_index().items()},
        "cv_best_macro_f1_training_only": round(float(search.best_score_), 4),
        "best_params": search.best_params_,
        "ml": ml,
        "rule_baseline": baseline,
        "evaluation_note": (
            "A single held-out split is preliminary; use larger datasets, "
            "group-aware splits where relevant, and repeated independent evaluations."
        ),
    }

    model_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.parent.mkdir(parents=True, exist_ok=True)
    # Write model first, report second; report controls whether inference is enabled.
    joblib.dump(search.best_estimator_, model_file)
    report_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def read_report(report_file: Path | None = None) -> dict | None:
    path = Path(report_file) if report_file else REPORT_FILE
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def active_model_status() -> str:
    report = read_report()
    if report and report.get("deployment_eligible") and MODEL_FILE.is_file():
        return "Logistic Regression active (preliminary held-out evaluation)"
    return "Explainable rule baseline active (no qualified ML model)"


def predict_suitability(
    compatibility: float, similarity: float,
    *, model_file: Path | None = None, report_file: Path | None = None,
) -> dict:
    """Return classification with transparent source, no fabricated confidence."""
    baseline_index = rule_class(compatibility, similarity)
    out = {
        "index": baseline_index,
        "label": CLASS_NAMES[baseline_index],
        "color": CLASS_COLORS[baseline_index],
        "source": "Rule-based baseline",
        "model_probability": None,
    }
    report = read_report(report_file)
    path = Path(model_file) if model_file else MODEL_FILE
    if not (report and report.get("deployment_eligible") and path.is_file()):
        return out
    try:
        # This artifact is written by our own trainer. Never load untrusted
        # uploaded model files: joblib/pickle files can execute arbitrary code.
        model = joblib.load(path)
        values = pd.DataFrame([[compatibility, similarity]], columns=list(FEATURES))
        predicted = int(model.predict(values)[0])
        if predicted not in CLASS_NAMES:
            return out
        proba = model.predict_proba(values)[0]
        class_index = list(model.classes_).index(predicted)
        out.update({
            "index": predicted,
            "label": CLASS_NAMES[predicted],
            "color": CLASS_COLORS[predicted],
            "source": "Logistic Regression (held-out evaluation)",
            "model_probability": round(float(proba[class_index]) * 100, 2),
        })
    except (OSError, ValueError, KeyError, IndexError, AttributeError):
        pass  # Preserve rule fallback if an artifact is missing or incompatible.
    return out
