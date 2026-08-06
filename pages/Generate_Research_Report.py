import streamlit as st
from api import generate_report

st.title("Generate Research Report")
topic = st.text_input("Research Topic")

if st.button("Generate"):
    with st.spinner("Generating report..."):
        response = generate_report(topic)

    if response.status_code == 200:
        data = response.json()
        st.subheader("Research Report")
        st.write(data["report"])
        st.subheader("Citations")
        for citation in data["citations"]:
            st.write("-", citation)
    else:
        st.error("Generation Failed")