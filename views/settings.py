import streamlit as st
import sqlite3
import os

DB_PATH = "database/users.db"

def get_all_users():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, role FROM recruiters")
        users = cursor.fetchall()
        conn.close()
        return users
    except Exception:
        return []

def add_user(username, password, role):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO recruiters (username, password, role) VALUES (?, ?, ?)",
                       (username, password, role))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    except Exception:
        return False

def delete_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM recruiters WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

def change_password(username, new_password):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE recruiters SET password = ? WHERE username = ?",
                       (new_password, username))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

def show_settings():
    st.markdown("## ⚙️ Settings")
    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(["👤 Profile", "🔐 Security", "👥 User Management", "ℹ️ About"])

    with tab1:
        st.markdown("### 👤 Profile Settings")
        st.markdown(f"""
        <div style='background:#1E1E2E; border-radius:12px; padding:24px; margin-bottom:16px;'>
            <h3 style='color:#4F8EF7;'>👤 {st.session_state.get("username", "Recruiter")}</h3>
            <p style='color:#aaa;'>Role: <b style='color:#FF9F43;'>{st.session_state.get("role", "Recruiter")}</b></p>
            <p style='color:#aaa;'>Institution: <b style='color:#fff;'>Neil Gogte Institute of Technology</b></p>
            <p style='color:#aaa;'>Department: <b style='color:#fff;'>Computer Science and Engineering</b></p>
            <p style='color:#aaa;'>System: <b style='color:#fff;'>AI Resume Evaluation & Candidate Ranking System</b></p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### ✏️ Update Display Name")
        with st.form("profile_form"):
            new_display = st.text_input("Display Name", value=st.session_state.get("username", ""))
            new_role_display = st.selectbox("Role", ["Recruiter", "HR Manager", "Admin"],
                                            index=0 if st.session_state.get("role", "Recruiter") == "Recruiter" else 1)
            if st.form_submit_button("Update Profile", use_container_width=True):
                st.session_state.username = new_display
                st.session_state.role = new_role_display
                st.success("✅ Profile updated successfully!")

    with tab2:
        st.markdown("### 🔐 Change Password")
        with st.form("password_form"):
            current_pass = st.text_input("Current Password", type="password")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")
            submitted = st.form_submit_button("Change Password", use_container_width=True)
            if submitted:
                if not current_pass or not new_pass or not confirm_pass:
                    st.error("❌ All fields are required.")
                elif new_pass != confirm_pass:
                    st.error("❌ New passwords do not match.")
                elif len(new_pass) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                else:
                    try:
                        conn = sqlite3.connect(DB_PATH)
                        cursor = conn.cursor()
                        cursor.execute(
                            "SELECT * FROM recruiters WHERE username = ? AND password = ?",
                            (st.session_state.username, current_pass)
                        )
                        user = cursor.fetchone()
                        conn.close()
                        if user:
                            success = change_password(st.session_state.username, new_pass)
                            if success:
                                st.success("✅ Password changed successfully!")
                            else:
                                st.error("❌ Failed to update password.")
                        else:
                            st.error("❌ Current password is incorrect.")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

        st.markdown("---")
        st.markdown("### 🛡️ Session Information")
        st.markdown(f"""
        <div style='background:#1E1E2E; border-radius:10px; padding:16px;'>
            <p style='color:#aaa;'>Logged in as: <b style='color:#4F8EF7;'>{st.session_state.get("username", "N/A")}</b></p>
            <p style='color:#aaa;'>Session Role: <b style='color:#FF9F43;'>{st.session_state.get("role", "N/A")}</b></p>
            <p style='color:#aaa;'>Status: <b style='color:#28C76F;'>Active ✅</b></p>
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 👥 User Management")
        users = get_all_users()
        if users:
            import pandas as pd
            users_df = pd.DataFrame(users, columns=["ID", "Username", "Role"])
            st.dataframe(users_df, use_container_width=True, hide_index=True)
        else:
            st.info("No users found in the database.")

        st.markdown("---")
        st.markdown("### ➕ Add New User")
        with st.form("add_user_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            new_role = st.selectbox("Role", ["Recruiter", "HR Manager", "Admin"])
            if st.form_submit_button("Add User", use_container_width=True):
                if not new_username or not new_password:
                    st.error("❌ Username and password are required.")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                else:
                    success = add_user(new_username, new_password, new_role)
                    if success:
                        st.success(f"✅ User '{new_username}' added successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ Username '{new_username}' already exists.")

        st.markdown("---")
        st.markdown("### 🗑️ Remove User")
        users_list = get_all_users()
        if users_list:
            user_options = {f"{u[1]} (ID: {u[0]})": u[0] for u in users_list
                           if u[1] != st.session_state.get("username", "")}
            if user_options:
                with st.form("delete_user_form"):
                    selected_user_str = st.selectbox("Select User to Remove", list(user_options.keys()))
                    if st.form_submit_button("Remove User", use_container_width=True):
                        user_id = user_options[selected_user_str]
                        success = delete_user(user_id)
                        if success:
                            st.success(f"✅ User removed successfully.")
                            st.rerun()
                        else:
                            st.error("❌ Failed to remove user.")
            else:
                st.info("No other users to remove.")

    with tab4:
        st.markdown("### ℹ️ About the System")
        st.markdown("""
        <div style='background:#1E1E2E; border-radius:12px; padding:28px;'>
            <h2 style='color:#4F8EF7; text-align:center;'>🚀 AI Resume Evaluation & Candidate Ranking System</h2>
            <p style='color:#aaa; text-align:center;'>Version 1.0 | June 2026</p>
            <hr style='border-color:#2D2D44;'>
            <h4 style='color:#FF9F43;'>📚 Project Details</h4>
            <p style='color:#ccc;'>This system was developed as a Mini Project by students of 
            Neil Gogte Institute of Technology, Hyderabad for automating resume evaluation 
            and candidate ranking using AI/NLP/ML techniques.</p>
            <h4 style='color:#FF9F43;'>👩‍💻 Developed By</h4>
            <ul style='color:#ccc;'>
                <li>Gadikota Bhavya Sai — 245323733024</li>
                <li>Gandhe Hasini — 245323733025</li>
                <li>Kumbala Deekshitha — 245323733034</li>
            </ul>
            <h4 style='color:#FF9F43;'>🎓 Guide</h4>
            <p style='color:#ccc;'>Dr. P. Vaishali — Head of Department (CSE)</p>
            <h4 style='color:#FF9F43;'>🏫 Institution</h4>
            <p style='color:#ccc;'>Neil Gogte Institute of Technology<br>
            Kachavanisingaram Village, Hyderabad, Telangana 500058<br>
            Affiliated to Osmania University | Approved by AICTE</p>
            <h4 style='color:#FF9F43;'>🛠️ Technologies Used</h4>
            <p style='color:#ccc;'>Python &bull; Streamlit &bull; NLP &bull; TF-IDF &bull; 
            Logistic Regression &bull; SQLite &bull; Plotly &bull; Scikit-learn &bull; 
            pdfplumber &bull; python-docx</p>
            <h4 style='color:#FF9F43;'>⚙️ System Features</h4>
            <ul style='color:#ccc;'>
                <li>Automated Resume Parsing (PDF & DOCX)</li>
                <li>NLP-based Skill Extraction & Normalization</li>
                <li>ATS Compatibility Scoring</li>
                <li>TF-IDF Similarity Analysis</li>
                <li>Manual Role Selection & Auto Role Detection</li>
                <li>Logistic Regression Candidate Prediction</li>
                <li>Interactive Analytics Dashboard</li>
                <li>Downloadable Reports (CSV & TXT)</li>
                <li>Recruiter Authentication (SQLite)</li>
                <li>Missing Skill Gap Analysis</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 📦 Dependency Check")
        deps = {
            "streamlit": True,
            "pandas": True,
            "plotly": True,
            "sqlite3": True,
            "pdfplumber": False,
            "python-docx": False,
            "scikit-learn": False,
        }
        try:
            import pdfplumber
            deps["pdfplumber"] = True
        except ImportError:
            pass
        try:
            import docx
            deps["python-docx"] = True
        except ImportError:
            pass
        try:
            import sklearn
            deps["scikit-learn"] = True
        except ImportError:
            pass

        for pkg, installed in deps.items():
            color = "#28C76F" if installed else "#EA5455"
            icon = "✅" if installed else "❌"
            st.markdown(f"""
            <div style='background:#1E1E2E; border-radius:6px; padding:8px 16px; margin-bottom:6px;
                        border-left:3px solid {color};'>
                <span style='color:{color};'>{icon}</span> 
                <span style='color:#fff;'>{pkg}</span>
                <span style='color:#888; float:right; font-size:0.8rem;'>
                    {"Installed" if installed else "Not installed — pip install " + pkg}
                </span>
            </div>
            """, unsafe_allow_html=True)