import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import io
from datetime import datetime

def show_reports():
    st.markdown("## 📈 Reports & Analytics")
    st.markdown("---")

    if "ranked_candidates" not in st.session_state or not st.session_state.ranked_candidates:
        st.info("📂 No data available. Please run Resume Analysis first.")
        st.markdown("""
        <div style='background:#1E1E2E; border-radius:12px; padding:30px; text-align:center;'>
            <h3 style='color:#4F8EF7;'>No Report Data Found</h3>
            <p style='color:#aaa;'>Navigate to <b>Resume Analysis</b>, upload resumes and evaluate them.</p>
            <p style='color:#aaa;'>Reports will be generated automatically after evaluation.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    results = st.session_state.ranked_candidates
    df = pd.DataFrame(results)

    st.markdown(f"**Report Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}")
    st.markdown(f"**Total Candidates Evaluated:** {len(df)}")
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        ("Total Candidates", len(df), "#4F8EF7"),
        ("Avg Compatibility", f"{round(df['compatibility'].mean(), 1)}%", "#28C76F"),
        ("Avg Final Score", round(df["final_score"].mean(), 2), "#FF9F43"),
        ("Selected Count", len(df[df["prediction"] == "Selected"]), "#EA5455"),
    ]
    cols = [col1, col2, col3, col4]
    for (label, val, color), col_widget in zip(metrics, cols):
        with col_widget:
            st.markdown(f"""
            <div style='background:#1E1E2E; border-radius:10px; padding:16px; 
                        border-left:4px solid {color}; text-align:center;'>
                <p style='color:{color}; margin:0; font-size:0.85rem;'>{label}</p>
                <h2 style='color:#fff; margin:4px 0;'>{val}</h2>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📋 Complete Candidate Report")

    table_data = []
    for r in results:
        table_data.append({
            "Rank": r["rank"],
            "Candidate": r["candidate"],
            "Role": r["role"],
            "Compatibility (%)": r["compatibility"],
            "TF-IDF Similarity (%)": r["similarity"],
            "Final Score": r["final_score"],
            "Suitability": r["prediction"],
            "Classification Source": r.get("prediction_source", "Rule-based baseline"),
            "ATS Status": r["ats_status"],
            "Skills Found": len(r["found_skills"]),
            "Skills Missing": len(r["missing_skills"]),
        })

    report_df = pd.DataFrame(table_data)
    st.dataframe(report_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    col_dl1, col_dl2 = st.columns(2)

    with col_dl1:
        csv_buffer = io.StringIO()
        report_df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Download Full Report (CSV)",
            data=csv_buffer.getvalue(),
            file_name=f"resume_evaluation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col_dl2:
        summary_lines = [
            f"AI Resume Evaluation Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total Candidates: {len(df)}",
            f"Average Compatibility: {round(df['compatibility'].mean(), 1)}%",
            f"Average Final Score: {round(df['final_score'].mean(), 2)}",
            f"",
            f"--- Candidate Rankings ---",
        ]
        for r in results:
            summary_lines.append(
                f"Rank {r['rank']}: {r['candidate']} | Role: {r['role']} | "
                f"Score: {r['final_score']} | Suitability: {r['prediction']}"
            )

        summary_text = "\n".join(summary_lines)
        st.download_button(
            label="📄 Download Summary (TXT)",
            data=summary_text,
            file_name=f"candidate_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    st.markdown("---")
    st.markdown("### 📊 Performance Analytics")

    col_a, col_b = st.columns(2)

    with col_a:
        fig_score = px.bar(
            df.sort_values("final_score", ascending=True),
            x="final_score",
            y="candidate",
            orientation="h",
            color="final_score",
            color_continuous_scale="Blues",
            title="Candidate Final Scores (Ranked)",
            template="plotly_dark",
            labels={"final_score": "Final Score", "candidate": "Candidate"}
        )
        fig_score.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
        st.plotly_chart(fig_score, use_container_width=True)

    with col_b:
        fig_compat = px.bar(
            df.sort_values("compatibility", ascending=True),
            x="compatibility",
            y="candidate",
            orientation="h",
            color="compatibility",
            color_continuous_scale="Greens",
            title="ATS Compatibility Scores",
            template="plotly_dark",
            labels={"compatibility": "ATS Score (%)", "candidate": "Candidate"}
        )
        fig_compat.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
        st.plotly_chart(fig_compat, use_container_width=True)

    col_c, col_d = st.columns(2)

    with col_c:
        pred_counts = df["prediction"].value_counts().reset_index()
        pred_counts.columns = ["Prediction", "Count"]
        fig_pred = px.pie(
            pred_counts,
            names="Prediction",
            values="Count",
            title="Suitability Classification Distribution",
            color_discrete_map={
                "Selected": "#28C76F",
                "Moderate": "#FF9F43",
                "Needs Improvement": "#EA5455"
            },
            template="plotly_dark"
        )
        fig_pred.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
        st.plotly_chart(fig_pred, use_container_width=True)

    with col_d:
        role_counts = df["role"].value_counts().reset_index()
        role_counts.columns = ["Role", "Count"]
        fig_roles = px.pie(
            role_counts,
            names="Role",
            values="Count",
            title="Role Distribution",
            template="plotly_dark"
        )
        fig_roles.update_layout(plot_bgcolor="#1E1E2E", paper_bgcolor="#1E1E2E", font_color="#fff")
        st.plotly_chart(fig_roles, use_container_width=True)

    st.markdown("---")
    st.markdown("### 🕸️ Candidate Skill Radar")

    skill_cols = ["compatibility", "similarity", "final_score"]
    for cand in results[:min(3, len(results))]:
        max_score = 100
        fig_radar = go.Figure()
        categories = ["ATS Compatibility", "TF-IDF Similarity", "Final Score (normalized)"]
        values = [
            cand["compatibility"],
            cand["similarity"],
            min(cand["final_score"], 100)
        ]
        fig_radar.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=cand["candidate"],
            line_color="#4F8EF7"
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
            title=f"Radar: {cand['candidate']}",
            template="plotly_dark",
            plot_bgcolor="#1E1E2E",
            paper_bgcolor="#1E1E2E",
            font_color="#fff"
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    st.markdown("---")
    st.markdown("### 📑 Skill Gap Analysis")
    for cand in results:
        found_pct = round(len(cand["found_skills"]) / max(1, len(cand["found_skills"]) + len(cand["missing_skills"])) * 100, 1)
        miss_pct = 100 - found_pct
        st.markdown(f"""
        <div style='background:#1E1E2E; border-radius:10px; padding:16px; margin-bottom:10px;'>
            <b style='color:#fff;'>{cand["candidate"]}</b> — <span style='color:#4F8EF7;'>{cand["role"]}</span><br>
            <div style='background:#2D2D44; border-radius:6px; height:14px; margin:8px 0; overflow:hidden;'>
                <div style='background:#28C76F; width:{found_pct}%; height:100%; display:inline-block;'></div>
            </div>
            <span style='color:#28C76F; font-size:0.8rem;'>Skills Found: {len(cand["found_skills"])} ({found_pct}%)</span>
            &nbsp;&nbsp;
            <span style='color:#EA5455; font-size:0.8rem;'>Missing: {len(cand["missing_skills"])} ({miss_pct}%)</span>
        </div>
        """, unsafe_allow_html=True)