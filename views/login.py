import streamlit as st
import sqlite3

DB_PATH = "database/users.db"

def authenticate(username, password):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM recruiters WHERE username = ? AND password = ?",
            (username, password)
        )
        user = cursor.fetchone()
        conn.close()
        return user
    except Exception as e:
        return None

def show_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style='text-align:center; padding: 40px 0 20px 0;'>
            <h1 style='font-size:2.5rem; color:#4F8EF7;'>🚀 AI Resume Evaluation System</h1>
            <p style='color:#888; font-size:1rem;'>ATS | NLP | Machine Learning</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style='background:#1E1E2E; border-radius:16px; padding:40px; 
                    box-shadow: 0 8px 32px rgba(79,142,247,0.15); border: 1px solid #2D2D44;'>
            <h2 style='color:#fff; text-align:center; margin-bottom:30px;'>🔐 Recruiter Login Portal</h2>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("👤 Username", placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            role = st.selectbox("🎯 Select Role", ["Recruiter", "HR Manager", "Admin"])
            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                if not username or not password:
                    st.error("❌ Please enter both username and password.")
                else:
                    user = authenticate(username, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.auth_username = user[1]
                        st.session_state.role = user[3]
                        st.success(f"✅ Welcome, {username}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password. Please try again.")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align:center; margin-top:24px; color:#555; font-size:0.85rem;'>
            <p>Default credentials: <b>admin</b> / <b>admin123</b></p>
            <p>Neil Gogte Institute of Technology &copy; 2026</p>
        </div>
        """, unsafe_allow_html=True)