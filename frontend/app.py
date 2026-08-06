import streamlit as st
import requests

# Config

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Autonomous Research Assistant",
    layout="wide"
)

st.title("Autonomous Research Assistant")

# Sidebar Navigation

page = st.sidebar.radio(
    "Navigation",
    [
        "Login",
        "Upload PDFs",
        "Generate Report"
    ]
)

# LOGIN PAGE

if page == "Login":

    st.header("Login")

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        response = requests.post(
            f"{BASE_URL}/login",
            json={
                "email": email,
                "password": password
            }
        )

        if response.status_code == 200:

            st.success("Login Successful")

            st.json(response.json())

        else:

            st.error(response.text)

# UPLOAD PAGE

elif page == "Upload PDFs":

    st.header("Upload PDF Files")

    uploaded_files = st.file_uploader(
        "Choose PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Upload"):

        if uploaded_files:

            files = []

            for file in uploaded_files:

                files.append(
                    (
                        "files",
                        (
                            file.name,
                            file.getvalue(),
                            "application/pdf"
                        )
                    )
                )

            response = requests.post(
                f"{BASE_URL}/upload",
                files=files
            )

            if response.status_code == 200:
                st.success("PDF Uploaded Successfully")
                st.json(response.json())

            else:
                st.error(response.text)

        else:
            st.warning("Please upload at least one PDF.")


# RESEARCH PAGE

elif page == "Generate Report":
    st.header("Generate Research Report")
    topic = st.text_input("Research Topic")

    if st.button("Generate Report"):
        if topic == "":
            st.warning("Enter a research topic.")
        else:

            with st.spinner("Generating Report..."):
                response = requests.post(
                    f"{BASE_URL}/research",
                    json={"topic": topic}
                )

            if response.status_code == 200:
                data = response.json()
                st.success("Report Generated")
                st.subheader("Research Report")
                st.write(data["report"])
                st.subheader("Citations")

                for citation in data["citations"]:
                    st.write("•", citation)

            else:
                st.error(response.text)