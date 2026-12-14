"""Admin-facing, explicit opt-in supervised learning experiment."""
import io
import json

import pandas as pd
import streamlit as st

from modules.ml_pipeline import (
    MIN_PER_CLASS, MIN_ROWS, active_model_status, read_report,
    train_and_evaluate,
)

LABEL_CSV_TEMPLATE = "resume_id,role,compatibility,similarity,label\n"


def show_ml_lab():
    st.title("🧪 ML Evaluation Lab")
    st.info(
        "Live classification uses the explainable rules until a Logistic "
        "Regression model trained on independently recruiter-labelled examples "
        "outperforms that baseline on the same held-out test examples."
    )
    st.caption(active_model_status())
    st.markdown(
        "**Required CSV:** `resume_id, role, compatibility, similarity, label`. "
        "Labels: `Selected`, `Moderate`, `Needs Improvement` (or 2, 1, 0). "
        "The labels must come from human assessment, not the scoring rules."
    )
    st.download_button(
        "Download blank labelling template (CSV)",
        data=LABEL_CSV_TEMPLATE,
        file_name="recruiter_labels_template.csv",
        mime="text/csv",
    )

    report = read_report()
    if report:
        st.subheader("Last evaluation")
        st.write(
            f"**Status:** {report['status']} — "
            f"{report['total_rows']} labelled examples "
            f"({report['training_rows']} training, {report['test_rows']} testing)"
        )
        st.write(report["reason"])
        st.table(pd.DataFrame({
            "Model": ["Logistic Regression", "Rule baseline"],
            "Held-out accuracy": [
                report["ml"]["accuracy"], report["rule_baseline"]["accuracy"]],
            "Held-out macro F1": [
                report["ml"]["macro_f1"], report["rule_baseline"]["macro_f1"]],
            "Selected recall": [
                report["ml"]["selected_recall"],
                report["rule_baseline"]["selected_recall"]],
        }))
        with st.expander("Details and confusion matrices"):
            st.json(report)

    uploaded = st.file_uploader(
        "Upload independently labelled recruiter CSV", type=["csv"],
        key="labelled_training_csv"
    )
    if uploaded is None:
        st.caption(
            f"Minimum: {MIN_ROWS} examples and {MIN_PER_CLASS} in each class. "
            "The application does not ship with invented recruiter labels."
        )
        return
    try:
        frame = pd.read_csv(io.BytesIO(uploaded.getvalue()))
        st.write("Rows:", len(frame))
        st.write("Columns:", ", ".join(frame.columns))
        st.write("Label distribution (provided data):")
        if "label" in frame:
            st.dataframe(frame["label"].value_counts().rename("Count"))
    except Exception as error:
        st.error(f"Invalid CSV: {error}")
        return

    independent = st.checkbox(
        "I confirm these labels were assigned independently by human reviewers "
        "(not generated from ATS thresholds or another model)."
    )
    st.warning(
        "Experimental use only. Remove candidate names and other unnecessary "
        "personal identifiers before upload. The application persists aggregated "
        "evaluation results and model parameters, not the uploaded CSV."
    )

    if st.button("Train, compare and evaluate", disabled=not independent):
        try:
            with st.spinner("Training and evaluating with a held-out test split..."):
                result = train_and_evaluate(
                    frame, independent_labels_confirmed=True)
            st.success(result["status"])
            st.write(result["reason"])
            st.table(pd.DataFrame({
                "Model": ["Logistic Regression", "Rule baseline"],
                "Accuracy": [result["ml"]["accuracy"], result["rule_baseline"]["accuracy"]],
                "Macro F1": [result["ml"]["macro_f1"], result["rule_baseline"]["macro_f1"]],
                "Selected recall": [
                    result["ml"]["selected_recall"],
                    result["rule_baseline"]["selected_recall"]],
            }))
            st.caption(
                "Metrics describe only this held-out evaluation; "
                "they are not a guarantee of hiring quality or fairness."
            )
        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Training could not complete: {error}")
