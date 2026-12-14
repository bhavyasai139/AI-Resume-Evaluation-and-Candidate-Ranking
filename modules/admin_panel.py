import streamlit as st
from modules.database import (
    add_recruiter,
    list_recruiters
)

def show_admin_panel():

    st.title("👑 Admin Panel")

    tab1, tab2 = st.tabs([
        "➕ Add Recruiter",
        "👥 View Users"
    ])

    with tab1:

        st.subheader("Add New Recruiter")

        with st.form("add_user"):

            username = st.text_input(
                "Username"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            role = st.selectbox(
                "Role",
                [
                    "Recruiter",
                    "HR Manager"
                ]
            )

            submit = st.form_submit_button(
                "Create User"
            )

            if submit:

                if username and password:

                    success = add_recruiter(
                        username,
                        password,
                        role
                    )

                    if success:
                        st.success(
                            "✅ User created successfully"
                        )
                    else:
                        st.error(
                            "❌ Username already exists"
                        )

                else:
                    st.warning(
                        "Enter username and password"
                    )

    with tab2:

        st.subheader("Registered Users")

        users = list_recruiters()

        st.dataframe(
            users,
            use_container_width=True
        )