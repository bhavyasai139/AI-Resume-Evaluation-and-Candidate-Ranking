"""
modules/ats_evaluator.py
ATS compatibility scoring, TF-IDF similarity, final score and ML prediction.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from config import (
    ROLE_SKILLS, ATS_STRONG, ATS_WEAK_BONUS, ATS_STRONG_BONUS,
    WEIGHT_COMPATIBILITY, WEIGHT_SIMILARITY
)
from modules.nlp_processor import preprocess_for_tfidf
from modules.ml_pipeline import predict_suitability

# ML training is intentionally NOT performed on module import.
# Train via the ML Evaluation page with independently assigned labels.


# ─── ATS Score ────────────────────────────────────────────────────────────────
def calculate_ats_score(found_skills: list[str], required_skills: list[str]) -> float:
    """
    Compatibility Score = (Matched / Total Required) × 100
    """
    if not required_skills:
        return 0.0
    matched = len(found_skills)
    total   = len(required_skills)
    return round((matched / total) * 100, 2)


def ats_status(score: float) -> tuple[str, str]:
    """Return (label, colour) for ATS status badge."""
    if score >= ATS_STRONG:
        return "Strong ATS Match ✅", "#10b981"
    elif score >= 40:
        return "Moderate ATS Match ⚠️", "#f59e0b"
    else:
        return "Weak ATS Match ❌", "#ef4444"


# ─── TF-IDF Similarity ───────────────────────────────────────────────────────
def calculate_tfidf_similarity(resume_text: str, role: str) -> float:
    """
    Build a pseudo job-description from role skills and compute cosine similarity.
    """
    required = ROLE_SKILLS.get(role, [])
    if not required:
        return 0.0

    job_text = preprocess_for_tfidf(" ".join(required))
    resume_processed = preprocess_for_tfidf(resume_text)

    if not resume_processed.strip() or not job_text.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer()
        matrix = vectorizer.fit_transform([resume_processed, job_text])
        sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(sim) * 100, 2)
    except Exception:
        return 0.0


# ─── Final Score ─────────────────────────────────────────────────────────────
def calculate_final_score(compatibility: float, similarity: float) -> float:
    """
    Final Score = (0.7 × Compatibility) + (0.2 × Similarity) + ATS Bonus
    ATS Bonus: ≥60 → 10, <60 → 5
    """
    bonus = ATS_STRONG_BONUS if compatibility >= ATS_STRONG else ATS_WEAK_BONUS
    score = (WEIGHT_COMPATIBILITY * compatibility) + (WEIGHT_SIMILARITY * similarity) + bonus
    return round(min(score, 100), 2)


# ─── Suitability classification ─────────────────────────────────────────────
def predict_candidate(compatibility: float, similarity: float) -> dict:
    """Use held-out-evaluated ML when eligible, otherwise transparent baseline."""
    prediction = predict_suitability(compatibility, similarity)
    prediction["confidence"] = None  # Legacy key; NOT an invented ML probability.
    return prediction


# ─── Full Candidate Evaluation ───────────────────────────────────────────────
def evaluate_candidate(
    resume_text: str,
    found_skills: list[str],
    required_skills: list[str],
    role: str,
) -> dict:
    """Run the complete evaluation pipeline and return a results dict."""
    ats_score  = calculate_ats_score(found_skills, required_skills)
    tfidf_sim  = calculate_tfidf_similarity(resume_text, role)
    final      = calculate_final_score(ats_score, tfidf_sim)
    prediction = predict_candidate(ats_score, tfidf_sim)
    status, status_color = ats_status(ats_score)

    return {
        "ats_score":    ats_score,
        "similarity":   tfidf_sim,
        "final_score":  final,
        "prediction":   prediction,
        "ats_status":   status,
        "ats_color":    status_color,
    }