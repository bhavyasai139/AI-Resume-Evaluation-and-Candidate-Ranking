import streamlit as st
import sqlite3
import os
from modules.admin_panel import show_admin_panel

st.set_page_config(
    page_title="AI Resume Evaluation System",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = "database/users.db"

def init_db():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recruiters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Recruiter'
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM recruiters")
    count = cursor.fetchone()[0]
    if count == 0:
        cursor.execute("INSERT INTO recruiters (username, password, role) VALUES (?, ?, ?)",
                       ("admin", "admin123", "Recruiter"))
        cursor.execute("INSERT INTO recruiters (username, password, role) VALUES (?, ?, ?)",
                       ("hr_manager", "hr2026", "Recruiter"))
    conn.commit()
    conn.close()

def load_css():
    css_path = os.path.join("assets", "css", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main():
    init_db()
    load_css()

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "page" not in st.session_state:
        st.session_state.page = "login"

    if not st.session_state.logged_in:
        from views.login import show_login
        show_login()
    else:
        with st.sidebar:
            st.markdown("## 🚀 AI Resume Evaluation")
            st.markdown(f"**👤 {st.session_state.username}**")
            st.markdown("---")
            nav_items = [
                "📊 Dashboard",
                "📄 Resume Analysis",
                "📈 Reports",
                "⚙️ Settings"
            ]

            if st.session_state.get("auth_username") == "admin":
                nav_items.append("🧪 ML Evaluation")
                nav_items.append("👑 Admin Panel")

            nav = st.radio(
                "Navigation",
                nav_items
            )
            st.markdown("---")
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.username = ""
                st.session_state.auth_username = ""
                st.session_state.page = "login"
                st.rerun()

        if nav == "📊 Dashboard":
            from views.dashboard import show_dashboard
            show_dashboard()
        elif nav == "📄 Resume Analysis":
            from views.resume_analysis import show_resume_analysis
            show_resume_analysis()
        elif nav == "📈 Reports":
            from views.reports import show_reports
            show_reports()
        elif nav == "⚙️ Settings":
            from views.settings import show_settings
            show_settings()
        elif nav == "🧪 ML Evaluation":
            from views.ml_lab import show_ml_lab
            show_ml_lab()
        elif nav == "👑 Admin Panel":
            from modules.admin_panel import show_admin_panel
            show_admin_panel()

if __name__ == "__main__":
    main()