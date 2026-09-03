import streamlit as st
from frontend.api import login

st.title("Login")

# =========================================================
# ALREADY LOGGED IN CHECK
# =========================================================

if st.session_state.get("logged_in", False):

    st.success(
        f"Already logged in as {st.session_state.email}"
    )

    st.info(
        "You can now go to Upload PDFs or Generate Report."
    )

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.email = ""

        # Uploaded data clear
        st.session_state.uploaded_files = []
        st.session_state.uploaded_file_names = []

        # Report data clear
        st.session_state.research_report = None
        st.session_state.citations = []

        st.success("Logged out successfully")

        st.rerun()

    st.stop()


# =========================================================
# LOGIN FORM
# =========================================================

email = st.text_input(
    "Email",
    value=st.session_state.get("email", "")
)

password = st.text_input(
    "Password",
    type="password"
)


# =========================================================
# LOGIN BUTTON
# =========================================================

if st.button("Login"):

    if not email or not password:

        st.warning(
            "Please enter email and password."
        )

    else:

        response = login(
            email,
            password
        )

        if response.status_code == 200:

            # Save login state
            st.session_state.logged_in = True
            st.session_state.email = email

            st.success(
                "Login Successful"
            )

            # Rerun so all pages get updated state
            st.rerun()

        else:

            try:
                st.error(
                    response.json()["detail"]
                )
            except:
                st.error(
                    "Login failed."
                )