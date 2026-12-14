import streamlit as st
import re
import io
import html
from config import ROLE_SKILLS, SKILL_ALIASES
from modules.ats_evaluator import (
    predict_candidate, calculate_final_score,
    calculate_ats_score as calculate_ats,
)
from modules.ml_pipeline import active_model_status

try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

ALL_SKILLS = list(set(
    skill
    for skills in ROLE_SKILLS.values()
    for skill in skills
))

def extract_text_from_pdf(file_bytes):
    if not PDF_AVAILABLE:
        return "pdfplumber not installed. Please install: pip install pdfplumber"
    try:
        text = ""
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"

def extract_text_from_docx(file_bytes):
    if not DOCX_AVAILABLE:
        return "python-docx not installed. Please install: pip install python-docx"
    try:
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        return f"Error extracting DOCX: {str(e)}"

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s\.\+\#]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def normalize_skills(text):
    for alias, canonical in SKILL_ALIASES.items():
        text = re.sub(r'\b' + re.escape(alias) + r'\b', canonical, text)
    return text

def extract_skills(text, required_skills):
    found = []
    for skill in required_skills:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text):
            found.append(skill)
    return found

def detect_role(text):
    best_role = "Python Developer"
    best_count = 0
    for role, skills in ROLE_SKILLS.items():
        count = sum(1 for s in skills if s.lower() in text)
        if count > best_count:
            best_count = count
            best_role = role
    return best_role

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_tfidf_similarity(resume_text, role_skills):
    role_text = " ".join(role_skills)

    try:
        vectorizer = TfidfVectorizer()

        matrix = vectorizer.fit_transform([
            resume_text.lower(),
            role_text.lower()
        ])

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(float(similarity) * 100, 2)

    except Exception:
        return 0.0

def show_resume_analysis():
    st.markdown("## 📄 Resume Analysis")
    st.caption(active_model_status())
    st.markdown("---")

    st.markdown("""
    <div style='background:#1E1E2E; border-radius:10px; padding:16px; margin-bottom:16px;'>
        <b style='color:#4F8EF7;'>■ Resume Processing Pipeline</b><br>
        <span style='color:#aaa; font-size:0.85rem;'>
            Resume Upload → Skill Extraction → ATS Evaluation → TF-IDF Similarity → Candidate Ranking → Suitability Classification
        </span>
    </div>
    """, unsafe_allow_html=True)

    feature_cols = st.columns(6)
    features = ["Resume Parsing", "Skill Matching", "ATS Scoring", "Auto Role Detection", "Logistic Regression", "Candidate Ranking"]
    colors = ["#28C76F"] * 6
    for i, (feat, col_widget) in enumerate(zip(features, feature_cols)):
        with col_widget:
            st.markdown(f"<div style='background:#28C76F22; border:1px solid #28C76F; border-radius:6px; padding:6px; text-align:center; font-size:0.75rem; color:#28C76F;'>✅ {feat}</div>", unsafe_allow_html=True)

    st.markdown("---")
    uploaded_files = st.file_uploader(
        "Upload Resumes (PDF or DOCX)",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )

    col_mode, col_role = st.columns(2)
    with col_mode:
        mode = st.radio("Select Mode", ["Manual Role Selection", "Auto Role Detection"])
    with col_role:
        if mode == "Manual Role Selection":
            selected_role = st.selectbox("Select Job Role", list(ROLE_SKILLS.keys()))
        else:
            selected_role = None
            st.info("🤖 Role will be auto-detected from resume skills.")

    st.markdown("---")
    if uploaded_files:
        col_info = st.columns(4)
        with col_info[0]:
            st.markdown(f"<div style='background:#1E1E2E; border-radius:8px; padding:12px; text-align:center;'><b style='color:#4F8EF7;'>Uploaded</b><br><span style='color:#fff; font-size:1.5rem;'>{len(uploaded_files)}</span></div>", unsafe_allow_html=True)
        with col_info[1]:
            st.markdown(f"<div style='background:#1E1E2E; border-radius:8px; padding:12px; text-align:center;'><b style='color:#28C76F;'>Mode</b><br><span style='color:#fff; font-size:0.9rem;'>{'Auto' if mode == 'Auto Role Detection' else 'Manual'}</span></div>", unsafe_allow_html=True)
        with col_info[2]:
            st.markdown(f"<div style='background:#1E1E2E; border-radius:8px; padding:12px; text-align:center;'><b style='color:#FF9F43;'>Classifier</b><br><span style='color:#fff; font-size:0.9rem;'>Logistic</span></div>", unsafe_allow_html=True)
        with col_info[3]:
            st.markdown(f"<div style='background:#1E1E2E; border-radius:8px; padding:12px; text-align:center;'><b style='color:#EA5455;'>ATS</b><br><span style='color:#28C76F; font-size:0.9rem;'>Enabled</span></div>", unsafe_allow_html=True)

        if st.button("🚀 Evaluate Resumes", use_container_width=True, type="primary"):
            results = []
            progress = st.progress(0)
            status = st.empty()

            for idx, file in enumerate(uploaded_files):
                status.text(f"Processing: {file.name} ...")
                # Process in memory; do not retain private resumes on disk.
                file_bytes = file.getvalue()

                if file.name.endswith(".pdf"):
                 text = extract_text_from_pdf(file_bytes)

                elif file.name.endswith(".docx"):
                    text = extract_text_from_docx(file_bytes)

                else:
                    text = ""

                if not text.strip() or text.startswith(("Error extracting", "pdfplumber not installed", "python-docx not installed")):
                    st.warning(f"Could not extract usable text from {file.name}; skipped.")
                    continue

                cleaned = clean_text(text)
                cleaned = normalize_skills(cleaned)

                if mode == "Auto Role Detection":
                    role = detect_role(cleaned)
                else:
                    role = selected_role

                required_skills = ROLE_SKILLS.get(role, [])
                found_skills = extract_skills(cleaned, required_skills)
                missing_skills = [s for s in required_skills if s not in found_skills]
                recommendations = []

                for skill in missing_skills:
                    recommendations.append(
                        f"Improve or add experience in {skill}"
                    )

                compatibility = calculate_ats(found_skills, required_skills)
                similarity = compute_tfidf_similarity(cleaned, required_skills)
                final_score = calculate_final_score(compatibility, similarity)
                prediction_data = predict_candidate(
                    compatibility,
                    similarity
                )

                prediction = prediction_data["label"]
                probability = prediction_data["model_probability"]

                ats_status = (
                    "Strong ATS Match" if compatibility >= 60 else
                    "Moderate ATS Match" if compatibility >= 40 else
                    "Weak ATS Match"
                )

                results.append({
                    "candidate": file.name,
                    "role": role,
                    "found_skills": found_skills,
                    "missing_skills": missing_skills,
                    "compatibility": compatibility,
                    "similarity": similarity,
                    "final_score": final_score,
                    "model_probability": probability,
                    "prediction_source": prediction_data["source"],
                    "prediction": prediction,
                    "ats_status": ats_status,
                    "text_length": len(text)
                })

                progress.progress((idx + 1) / len(uploaded_files))

            results.sort(key=lambda x: x["final_score"], reverse=True)
            if len({r["role"] for r in results}) > 1:
                st.warning(
                    "These resumes were evaluated for different roles; "
                    "compare ranks primarily within the same job role."
                )
            for i, r in enumerate(results):
                r["rank"] = i + 1

            st.session_state.ranked_candidates = results
            status.text("✅ Evaluation Complete!")
            st.success(f"✅ Successfully evaluated {len(results)} candidate(s)!")

    if "ranked_candidates" in st.session_state and st.session_state.ranked_candidates:
        results = st.session_state.ranked_candidates

        st.markdown("---")
        st.markdown("### 🏆 Top Candidates")
        top_candidates = results[:min(3, len(results))]
        top_cols = st.columns(len(top_candidates))
        medals = ["🥇", "🥈", "🥉"]
        for i, (cand, col_widget) in enumerate(zip(top_candidates, top_cols)):
            with col_widget:
                st.markdown(f"""
                <div style='background:#1E1E2E; border-radius:10px; padding:16px; text-align:center; 
                            border: 1px solid #4F8EF7;'>
                    <h3 style='color:#FFD700;'>{medals[i]}</h3>
                    <p style='color:#fff; font-weight:bold;'>{html.escape(cand["candidate"])}</p>
                    <p style='color:#4F8EF7;'>{cand["role"]}</p>
                    <p style='color:#28C76F; font-size:1.4rem; font-weight:bold;'>{cand["final_score"]}</p>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")
        tab1, tab2, tab3 = st.tabs(["🏆 Ranking", "📊 Analytics", "🃏 Candidate Cards"])

        with tab1:
            import pandas as pd

        table_data = []

        for r in results:
            table_data.append({
                "Rank": r["rank"],
                "Candidate": r["candidate"],
                "Role": r["role"],
                "Compatibility": f"{r['compatibility']}%",
                "TF-IDF": f"{round(r['similarity'], 2)}%",
                "Final Score": round(r["final_score"], 2),
                "Suitability": r["prediction"],
                "Classification Source": r["prediction_source"],
                "Model Class Probability (uncalibrated, %)":
                    r.get("model_probability"),
                "ATS Status": r["ats_status"]
            })

        df = pd.DataFrame(table_data)

        st.dataframe(
            df,
            use_container_width=True,
            height=320,
            hide_index=True
        )

        import io as _io

        csv_buffer = _io.StringIO()
        df.to_csv(csv_buffer, index=False)

        st.download_button(
            "📥 Download Report (CSV)",
            data=csv_buffer.getvalue(),
            file_name="candidate_ranking_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.caption(
            "To collect independent training labels, download the next CSV, "
            "have a qualified reviewer assign labels without relying on the "
            "scores or rule outputs, then upload it in Admin → ML Evaluation."
        )
        label_rows = [
            {
                "resume_id": f"{r['role']}::{r['candidate']}",
                "role": r["role"],
                "compatibility": r["compatibility"],
                "similarity": r["similarity"],
                "label": "",
            } for r in results
        ]
        st.download_button(
            "📥 Download CSV for independent recruiter labelling",
            data=pd.DataFrame(label_rows).to_csv(index=False),
            file_name="candidate_labelling_template.csv",
            mime="text/csv",
        )

        with tab2:
            import plotly.express as px
            import pandas as pd
            df_plot = pd.DataFrame(results)

            fig1 = px.bar(
                df_plot.sort_values("final_score", ascending=False),
                x="candidate",
                y="final_score",
                color="final_score",
                color_continuous_scale="Blues",
                title="Final Score by Candidate",
                template="plotly_dark"
            )
            fig1.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
            st.plotly_chart(fig1, use_container_width=True)

            col_g1, col_g2 = st.columns(2)
            with col_g1:
                fig2 = px.bar(
                    df_plot,
                    x="candidate",
                    y=["compatibility", "similarity"],
                    barmode="group",
                    title="ATS Compatibility vs TF-IDF Similarity",
                    template="plotly_dark",
                    color_discrete_map={"compatibility": "#4F8EF7", "similarity": "#28C76F"}
                )
                fig2.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
                st.plotly_chart(fig2, use_container_width=True)

            with col_g2:
                pred_counts = df_plot["prediction"].value_counts().reset_index()
                pred_counts.columns = ["Prediction", "Count"]
                fig3 = px.pie(
                    pred_counts,
                    names="Prediction",
                    values="Count",
                    title="Suitability Classification Distribution",
                    color_discrete_sequence=["#28C76F", "#FF9F43", "#EA5455"],
                    template="plotly_dark"
                )
                fig3.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
                st.plotly_chart(fig3, use_container_width=True)

        with tab3:
            for cand in results:
                if cand["compatibility"] >= 60:
                    ats_color = "#28C76F"
                    ats_text = f"🟢 Strong ATS Match — {cand['compatibility']}%"
                elif cand["compatibility"] >= 40:
                    ats_color = "#FF9F43"
                    ats_text = f"🟡 Moderate ATS Match — {cand['compatibility']}%"
                else:
                    ats_color = "#EA5455"
                    ats_text = f"🔴 Weak ATS Match — {cand['compatibility']}%"
                ml_color = "#28C76F" if cand["prediction"] == "Selected" else "#FF9F43" if cand["prediction"] == "Moderate" else "#EA5455"
                ml_icon = "✅" if cand["prediction"] == "Selected" else "⚠️" if cand["prediction"] == "Moderate" else "❌"

                probability_text = (
                    f" | Uncalibrated model probability: {cand['model_probability']}%"
                    if cand.get("model_probability") is not None else ""
                )

                st.markdown(f"""
                <div style='background:#1E1E2E; border-radius:12px; padding:20px; 
                            margin-bottom:16px; border:1px solid #2D2D44;'>
                    <h3 style='color:#fff;'>👤 {html.escape(cand["candidate"])}</h3>
                    <p style='color:#888;'>Role: <b style='color:#4F8EF7;'>{cand["role"]}</b> &nbsp;|&nbsp; 
                       Final Score: <b style='color:#FFD700;'>{cand["final_score"]}</b></p>
                    <div style='background:{ats_color}22; border:1px solid {ats_color}; border-radius:6px; 
                                padding:8px; margin-bottom:8px;'>
                        <span style='color:{ats_color};'>{ats_text}</span>
                    </div>
                    <div style='background:{ml_color}22; border:1px solid {ml_color};
                    border-radius:6px; padding:8px; margin-bottom:12px;'>
                    <span style='color:{ml_color};'>
                        {ml_icon} Suitability Classification: {cand["prediction"]}
                    </span>
                    <br>
                        <span style='color:#aaa; font-size:0.85rem;'>
                            Source: {cand["prediction_source"]}{probability_text}
                        </span>
                    </div>
                    <b style='color:#aaa;'>Skills Found ({len(cand["found_skills"])}):</b><br>
                    {"".join([f'<span style="background:#28C76F22; color:#28C76F; border:1px solid #28C76F; border-radius:4px; padding:2px 8px; margin:2px; display:inline-block; font-size:0.8rem;">✅ {s}</span>' for s in cand["found_skills"]])}
                    <br><br>
                    <b style='color:#aaa;'>Missing Skills ({len(cand["missing_skills"])}):</b><br>
                    {"".join([f'<span style="background:#EA545522; color:#EA5455; border:1px solid #EA5455; border-radius:4px; padding:2px 8px; margin:2px; display:inline-block; font-size:0.8rem;">❌ {s}</span>' for s in cand["missing_skills"]]) if cand["missing_skills"] else '<span style="color:#28C76F;">Excellent match for this role!</span>'}
                </div>
                """, unsafe_allow_html=True)

    elif not uploaded_files:
        st.info("📂 Please upload resumes above to begin evaluation.")