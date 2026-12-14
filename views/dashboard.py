import streamlit as st
import pandas as pd
import plotly.express as px


def show_dashboard():

    st.markdown("## 📊 Recruiter Dashboard")
    st.markdown("---")

    if (
        "ranked_candidates" in st.session_state
        and st.session_state.ranked_candidates
    ):

        df = pd.DataFrame(
            st.session_state.ranked_candidates
        )

        total = len(df)

        avg_ats = round(
            df["compatibility"].mean(),
            1
        )

        top_score = round(
            df["final_score"].max(),
            2
        )

        top_candidate = df.loc[
            df["final_score"].idxmax(),
            "candidate"
        ]

        selected_count = len(
            df[
                df["prediction"] == "Selected"
            ]
        )

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric(
                "📄 Resumes",
                total
            )

        with col2:
            st.metric(
                "✅ Evaluated",
                total
            )

        with col3:
            st.metric(
                "🎯 Avg ATS",
                f"{avg_ats}%"
            )

        with col4:
            st.metric(
                "🏆 Top Score",
                top_score
            )

        with col5:
            st.metric(
                "🎯 Selected",
                selected_count
            )

        st.markdown("---")

        st.subheader(
            f"🏆 Top Candidate: {top_candidate}"
        )

        columns_to_show = [
            "rank",
            "candidate",
            "role",
            "compatibility",
            "similarity",
            "final_score",
            "prediction"
        ]

        if "prediction_source" in df.columns:
            columns_to_show.append("prediction_source")
        if "model_probability" in df.columns:
            columns_to_show.append("model_probability")

        top_df = df[
            columns_to_show
        ].sort_values(
            by="final_score",
            ascending=False
        )

        st.dataframe(
            top_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")

        col_a, col_b = st.columns(2)

        with col_a:

            st.subheader(
                "📈 Final Score Distribution"
            )

            fig_bar = px.bar(
                df.sort_values(
                    "final_score",
                    ascending=False
                ),
                x="candidate",
                y="final_score",
                color="final_score",
                template="plotly_dark"
            )

            st.plotly_chart(
                fig_bar,
                use_container_width=True
            )

        with col_b:

            st.subheader(
                "🥧 Prediction Distribution"
            )

            pred_counts = (
                df["prediction"]
                .value_counts()
                .reset_index()
            )

            pred_counts.columns = [
                "Prediction",
                "Count"
            ]

            fig_pie = px.pie(
                pred_counts,
                names="Prediction",
                values="Count",
                template="plotly_dark"
            )

            st.plotly_chart(
                fig_pie,
                use_container_width=True
            )

        st.markdown("---")

        st.subheader(
            "🎯 ATS vs Similarity"
        )

        fig_scatter = px.scatter(
            df,
            x="compatibility",
            y="similarity",
            size="final_score",
            color="prediction",
            hover_name="candidate",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_scatter,
            use_container_width=True
        )

    else:

        st.info(
            "📂 No analysis data found. "
            "Go to Resume Analysis and evaluate resumes."
        )

        st.markdown(
            """
            ### 🚀 Getting Started

            1. Upload resumes

            2. Select role

            3. Evaluate resumes

            4. View rankings and analytics
            """
        )