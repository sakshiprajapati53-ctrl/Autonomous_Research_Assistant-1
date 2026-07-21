import streamlit as st
import requests

st.set_page_config(page_title="Research Assistant")

st.title("📄 Autonomous Research Assistant")

uploaded_files = st.file_uploader(
    "Upload PDF Files",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Upload"):
    if uploaded_files:
        files = []
        for file in uploaded_files:
            files.append(("files",(file.name,file,"application/pdf")))

        response = requests.post(
            "http://127.0.0.1:8000/upload",
            files=files
        )

        if response.status_code == 200:
            st.success("Files Uploaded Successfully")
            st.json(response.json())

        else:
            st.error(response.text)

    else:
        st.warning("Please upload PDFs")