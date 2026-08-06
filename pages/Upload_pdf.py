import streamlit as st
from api import upload_pdf

st.title("Upload PDFs")
files = st.file_uploader(
    "Choose PDF Files",
    type="pdf",
    accept_multiple_files=True
)

if st.button("Upload"):
    for file in files:
        response = upload_pdf(file)
    st.success("Uploaded Successfully")