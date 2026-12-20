import streamlit as st
import requests
from html import escape
from io import BytesIO
from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from api import (signup,login,Upload_pdf,Generate_Research_Report,Download_Research_Report,ask_question)

# PAGE CONFIG
st.set_page_config(
    page_title="Autonomous Research Assistant",
    layout="wide"
)

# PDF GENERATION
def create_pdf(report_text):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []
    for line in report_text.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 8))
            continue

        # Escape HTML characters for ReportLab
        safe_line = escape(line)

        if line.startswith("### "):
            safe_line = escape(line[4:])
            story.append(Paragraph(safe_line, styles["Heading3"]))

        elif line.startswith("## "):
            safe_line = escape(line[3:])
            story.append(Paragraph(safe_line, styles["Heading2"]))

        elif line.startswith("# "):
            safe_line = escape(line[2:])
            story.append(Paragraph(safe_line, styles["Heading1"]))

        else:
            story.append(Paragraph(safe_line, styles["BodyText"]))
        story.append(Spacer(1, 8))

    doc.build(story)
    buffer.seek(0)
    return buffer

# SESSION STATE

defaults = {
    "logged_in": False,
    "email": "",
    "uploaded_file_names": [],
    "research_report": "",
    "citations": [],
    "message_history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# MAIN TITLE
st.title("Autonomous Research Assistant")
st.caption("AI-powered multi-agent research and report generation system")

# SIDEBAR
st.sidebar.title("ResearchAI")
st.sidebar.caption("Autonomous Research Assistant")

if st.session_state.logged_in:
    st.sidebar.success(f"Logged in as: {st.session_state.email}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.email = ""

        st.session_state.uploaded_file_names = []
        st.session_state.research_report = ""
        st.session_state.citations = []
        st.session_state.message_history = []
        st.rerun()

page = st.sidebar.radio(
    "Navigation",
    [
        "Login / Signup",
        "Upload PDFs",
        "Generate Report",
        "Chatbot"
    ]
)

# LOGIN / SIGNUP PAGE
if page == "Login / Signup":
    st.header("Account")
    login_tab, signup_tab = st.tabs(["Login", "Create Account"])

    # LOGIN
    with login_tab:
        st.subheader("Login to ResearchAI")
        email = st.text_input(
            "Email",
            key="login_email"
        )
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )
        if st.button("Login", key="login_button"):
            if not email.strip() or not password:
                st.warning("Please enter email and password.")
            else:
                try:
                    response = login(email.strip(),password)
                    if response.status_code == 200:

                        st.session_state.logged_in = True
                        st.session_state.email = email.strip()

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        try:
                            error = response.json().get(
                                "detail",
                                response.text
                            )
                        except ValueError:
                            error = response.text
                        st.error(error)
                except requests.exceptions.ConnectionError:
                    st.error(
                        "FastAPI server is not running. "
                        "Start the backend first."
                    )

                except requests.exceptions.RequestException as e:
                    st.error(f"Login request failed: {e}")

    # SIGNUP
    with signup_tab:
        st.subheader("Create a New Account")
        new_name = st.text_input(
            "Full Name",
            key="signup_name"
        )
        new_email = st.text_input(
            "Email Address",
            key="signup_email"
        )
        new_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )
        if st.button("Create Account", key="signup_button"):

            if not new_name.strip() or not new_email.strip():
                st.warning("Please fill in all fields.")
            elif not new_password:
                st.warning("Please enter a password.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 8:
                st.warning("Password must contain at least 8 characters")

            else:
                try:
                    response = signup(
                        new_name.strip(),
                        new_email.strip(),
                        new_password
                    )
                    if response.status_code in (200, 201):
                        st.success(
                            "Account created successfully! "
                            "Please login."
                        )
                    else:
                        try:
                            error = response.json().get(
                                "detail",
                                response.text
                            )
                        except ValueError:
                            error = response.text

                        st.error(error)
                except requests.exceptions.ConnectionError:
                    st.error("FastAPI server is not running.")

                except requests.exceptions.RequestException as e:
                    st.error(f"Signup request failed: {e}")

# UPLOAD PDF PAGE

elif page == "Upload PDFs":
    st.header("Upload Research Documents")
    if not st.session_state.logged_in:
        st.warning("Please login first.")
        st.stop()

    st.info(f"Logged in as: {st.session_state.email}")
    uploaded_files = st.file_uploader(
        "Choose PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write("Selected Documents:")
        for file in uploaded_files:
            st.write(f"{file.name}")

    if st.button("Upload PDFs"):
        if not uploaded_files:
            st.warning("Please select at least one PDF.")
        else:
            try:
                with st.spinner("Uploading PDF documents..."):
                    response = Upload_pdf(uploaded_files)
                if response.status_code in (200, 201):
                    st.success("PDFs uploaded successfully!")
                    st.session_state.uploaded_file_names = [
                        file.name for file in uploaded_files
                    ]
                    st.json(response.json())

                else:
                    try:
                        error = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error = response.text

                    st.error(error)
            except requests.exceptions.ConnectionError:
                st.error("FastAPI server is not running.")

            except requests.exceptions.RequestException as e:
                st.error(f"Upload failed: {e}")

            except Exception as e:
                st.error(f"Unexpected error: {e}")

    if st.session_state.uploaded_file_names:
        st.divider()
        st.subheader("Uploaded Documents")

        for file_name in st.session_state.uploaded_file_names:
            st.write(f"{file_name}")

# GENERATE RESEARCH REPORT PAGE
elif page == "Generate Report":
    st.header("Generate Research Report")
    if not st.session_state.logged_in:
        st.warning("Please login first.")
        st.stop()

    if not st.session_state.uploaded_file_names:
        st.warning("Please upload at least one PDF first.")
        st.stop()

    st.subheader("Your Uploaded Documents")
    for file_name in st.session_state.uploaded_file_names:
        st.write(f"{file_name}")

    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Artificial Intelligence in Healthcare"
    )
    if st.button("Generate Research Report"):
        if not topic.strip():
            st.warning("Please enter a research topic.")
        else:
            try:
                with st.spinner("Research agents are working... Please wait."):
                    response = Generate_Research_Report(topic.strip())
                if response.status_code == 200:
                    data = response.json()
                    report = data.get("report", "")
                    if not report.strip():
                        st.error("Backend returned an empty report.")
                    else:
                        st.session_state.research_report = report
                        st.session_state.citations = data.get("citations",[])
                        st.success("Research report generated successfully!")
                else:
                    try:
                        error = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error = response.text
                    st.error(error)

            except requests.exceptions.ConnectionError:
                st.error("FastAPI server is not running.")

            except requests.exceptions.Timeout:
                st.error(
                    "Research request timed out. "
                    "Try increasing the API timeout."
                )

            except requests.exceptions.RequestException as e:
                st.error(f"Research request failed: {e}")

            except Exception as e:
                st.error(f"Unexpected error: {e}")

    # DISPLAY GENERATED REPORT
    if st.session_state.research_report:
        st.divider()
        st.subheader("Research Report")
        st.markdown(st.session_state.research_report)

        # DOWNLOAD PDF
        pdf_file = create_pdf(st.session_state.research_report)
        st.download_button(
            label=" Download Research Report",
            data=pdf_file,
            file_name="research_report.pdf",
            mime="application/pdf"
        )
        # CITATION
        st.divider()
        st.subheader(" Citations")
        if st.session_state.citations:
            for citation in st.session_state.citations:
                if isinstance(citation, dict):
                    st.write(
                        citation.get(
                            "title",
                            str(citation)
                        )
                    )
                    if citation.get("url"):
                        st.markdown(
                            f"[Open Source]({citation['url']})"
                        )

                else:
                    st.write(f"• {citation}")

        else:
            st.info("No citations available.")

# CHATBOT PAGE
elif page == "Chatbot":
    st.header("ResearchAI Chatbot")
    if not st.session_state.logged_in:
        st.warning("Please login first.")
        st.stop()
    st.write("Ask questions using the ResearchAI assistant")

    if st.session_state.research_report:
        st.success("Research report is available in this session")
    else:
        st.info(
            "You can chat normally. Generate a research report "
            "to keep your research context available in the UI."
        )

    # NEW CHAT
    if st.button("New Chat"):
        st.session_state.message_history = []
        st.rerun()

    # DISPLAY CHAT HISTORY
    for message in st.session_state.message_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # CHAT INPUT
    user_input = st.chat_input("Ask anything...")
    if user_input:
        st.session_state.message_history.append(
            {
                "role": "user",
                "content": user_input
            }
        )
        with st.chat_message("user"):
            st.markdown(user_input)

        # CALL FASTAPI /ask ENDPOINT
        with st.chat_message("assistant"):
            try:
                with st.spinner("ResearchAI is thinking..."):
                    response = ask_question(user_input)
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get(
                        "answer",
                        "No answer returned by the server."
                    )
                    st.markdown(answer)
                    st.session_state.message_history.append(
                        {
                            "role": "assistant",
                            "content": answer
                        }
                    )
                else:
                    try:
                        error = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error = response.text
                    st.error(error)

            except requests.exceptions.ConnectionError:
                st.error("FastAPI server is not running.")
            except requests.exceptions.RequestException as e:
                st.error(f"Chat request failed: {e}")

            except Exception as e:
                st.error(f"Chatbot error: {e}")
