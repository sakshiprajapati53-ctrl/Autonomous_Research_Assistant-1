import streamlit as st
from frontend.api import generate_report

st.title("Generate Research Report")

# =========================================================
# LOGIN CHECK
# =========================================================

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()


# =========================================================
# UPLOAD CHECK
# =========================================================

if not st.session_state.get("uploaded_file_names"):
    st.warning("Please upload at least one PDF first.")
    st.stop()


# =========================================================
# SHOW LOGGED-IN USER
# =========================================================

st.info(
    f"Logged in as: {st.session_state.email}"
)


# =========================================================
# SHOW UPLOADED FILES
# =========================================================

st.subheader("Uploaded Documents")

for file_name in st.session_state.uploaded_file_names:
    st.write(f"📄 {file_name}")


# =========================================================
# RESEARCH TOPIC
# =========================================================

topic = st.text_input(
    "Research Topic"
)


# =========================================================
# GENERATE REPORT
# =========================================================

if st.button("Generate"):

    if not topic.strip():

        st.warning("Please enter a research topic.")

    else:

        with st.spinner("Generating report..."):

            response = generate_report(topic)

        if response.status_code == 200:

            data = response.json()

            # Save report in session state
            st.session_state.research_report = data["report"]

            st.session_state.citations = data["citations"]

            st.success("Report Generated Successfully")


# =========================================================
# SHOW REPORT
# =========================================================

if st.session_state.get("research_report"):

    st.subheader("Research Report")

    st.write(
        st.session_state.research_report
    )


# =========================================================
# SHOW CITATIONS
# =========================================================

if st.session_state.get("citations"):

    st.subheader("Citations")

    for citation in st.session_state.citations:

        st.write("-", citation)