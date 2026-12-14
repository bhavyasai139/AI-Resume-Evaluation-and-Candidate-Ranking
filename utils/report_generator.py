"""
utils/report_generator.py
CSV report generation for recruiter download.
"""
import pandas as pd
import io


def generate_csv_report(candidates: list[dict]) -> bytes:
    """
    Build a CSV from the evaluated candidates list and return as bytes.
    Each dict should contain: name, role, ats_score, similarity, final_score, prediction, found_skills, missing_skills
    """
    rows = []
    for c in candidates:
        rows.append({
            "Rank":            c.get("rank", "-"),
            "Candidate":       c.get("name", "Unknown"),
            "Role":            c.get("role", "-"),
            "ATS Score (%)":   c.get("ats_score", 0),
            "TF-IDF Sim (%)":  c.get("similarity", 0),
            "Final Score":     c.get("final_score", 0),
            "ML Prediction":   c.get("prediction", {}).get("label", "-"),
            "ATS Status":      c.get("ats_status", "-"),
            "Found Skills":    ", ".join(c.get("found_skills", [])),
            "Missing Skills":  ", ".join(c.get("missing_skills", [])),
        })

    df = pd.DataFrame(rows)
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()


def generate_summary_stats(candidates: list[dict]) -> dict:
    """Return aggregate stats for the dashboard metrics."""
    if not candidates:
        return {
            "total": 0, "avg_ats": 0, "avg_sim": 0,
            "avg_final": 0, "selected": 0, "moderate": 0, "needs_improvement": 0,
        }
    total   = len(candidates)
    avg_ats = round(sum(c.get("ats_score", 0) for c in candidates) / total, 1)
    avg_sim = round(sum(c.get("similarity", 0) for c in candidates) / total, 1)
    avg_fin = round(sum(c.get("final_score", 0) for c in candidates) / total, 1)

    pred_counts = {"Selected": 0, "Moderate": 0, "Needs Improvement": 0}
    for c in candidates:
        label = c.get("prediction", {}).get("label", "Needs Improvement")
        pred_counts[label] = pred_counts.get(label, 0) + 1

    return {
        "total":            total,
        "avg_ats":          avg_ats,
        "avg_sim":          avg_sim,
        "avg_final":        avg_fin,
        "selected":         pred_counts.get("Selected", 0),
        "moderate":         pred_counts.get("Moderate", 0),
        "needs_improvement":pred_counts.get("Needs Improvement", 0),
    }