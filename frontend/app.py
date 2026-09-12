import streamlit as st
import requests
import uuid
from langchain_core.messages import HumanMessage, AIMessage
from agents.chatbot_graph import chatbot,retrieve_all_threads
# FOR REPORT DOWNLOAD
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from io import BytesIO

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

    for paragraph in report_text.split("\n"):

        paragraph = paragraph.strip()

        if paragraph:

            story.append(
                Paragraph(
                    paragraph,
                    styles["BodyText"]
                )
            )

            story.append(
                Spacer(1, 8)
            )

    doc.build(story)

    buffer.seek(0)

    return buffer

# =========================================================
# CONFIG
# =========================================================

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Autonomous Research Assistant",
    page_icon="🔎",
    layout="wide"
)


# =========================================================
# CHATBOT UTILITY FUNCTIONS
# =========================================================

def generate_thread_id():
    return str(uuid.uuid4())


def add_thread(thread_id):

    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)


def reset_chat():

    thread_id = generate_thread_id()

    st.session_state["thread_id"] = thread_id
    st.session_state["message_history"] = []

    add_thread(thread_id)


def load_conversation(thread_id):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    state = chatbot.get_state(config)

    messages = state.values.get("messages", [])

    temp_messages = []

    for msg in messages:

        if isinstance(msg, HumanMessage):
            role = "user"

        elif isinstance(msg, AIMessage):
            role = "assistant"

        else:
            continue

        temp_messages.append({
            "role": role,
            "content": msg.content
        })

    return temp_messages


# =========================================================
# SESSION STATE
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "email" not in st.session_state:
    st.session_state.email = ""

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

if "uploaded_file_names" not in st.session_state:
    st.session_state.uploaded_file_names = []

if "research_report" not in st.session_state:
    st.session_state.research_report = None

if "citations" not in st.session_state:
    st.session_state.citations = []

if "message_history" not in st.session_state:
    st.session_state.message_history = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state.chat_threads = []


# Add current thread
add_thread(st.session_state.thread_id)


# =========================================================
# MAIN TITLE
# =========================================================

st.title("🔎 Autonomous Research Assistant")


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("ResearchAI")
st.sidebar.caption("Autonomous Research Assistant")

if st.session_state.logged_in:

    st.sidebar.success(
        f"Logged in as:\n{st.session_state.email}"
    )


page = st.sidebar.radio(
    "Navigation",
    [
        "Login",
        "Upload PDFs",
        "Generate Report",
        "Chatbot"
    ]
)


# =========================================================
# LOGIN PAGE
# =========================================================

if page == "Login":

    st.header("🔐 Login")

    if st.session_state.logged_in:

        st.success(
            f"You are logged in as {st.session_state.email}"
        )

        if st.button("Logout"):

            st.session_state.logged_in = False
            st.session_state.email = ""

            st.session_state.uploaded_files = []
            st.session_state.uploaded_file_names = []

            st.session_state.research_report = None
            st.session_state.citations = []

            st.session_state.message_history = []

            st.success("Logged out successfully")

            st.rerun()

    else:

        email = st.text_input(
            "Email",
            value=st.session_state.email
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            if not email or not password:

                st.warning(
                    "Please enter email and password."
                )

            else:

                try:

                    response = requests.post(
                        f"{BASE_URL}/login",
                        json={
                            "email": email,
                            "password": password
                        }
                    )

                    if response.status_code == 200:

                        st.session_state.logged_in = True
                        st.session_state.email = email

                        st.success("Login Successful")

                        st.rerun()

                    else:

                        st.error(response.text)

                except requests.exceptions.ConnectionError:

                    st.error(
                        "FastAPI server is not running."
                    )


# =========================================================
# UPLOAD PDF PAGE
# =========================================================

elif page == "Upload PDFs":

    st.header("📄 Upload PDF Files")

    if not st.session_state.logged_in:

        st.warning("Please login first.")
        st.stop()

    st.info(
        f"Logged in as: {st.session_state.email}"
    )

    uploaded_files = st.file_uploader(
        "Choose PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.session_state.uploaded_file_names:

        st.subheader("Uploaded Files")

        for file_name in st.session_state.uploaded_file_names:
            st.write(f"📄 {file_name}")

    if st.button("Upload"):

        if not uploaded_files:

            st.warning(
                "Please upload at least one PDF."
            )

        else:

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

            try:

                response = requests.post(
                    f"{BASE_URL}/upload",
                    files=files
                )

                if response.status_code == 200:

                    st.success(
                        "PDF Uploaded Successfully"
                    )

                    st.session_state.uploaded_files = uploaded_files

                    st.session_state.uploaded_file_names = [
                        file.name
                        for file in uploaded_files
                    ]

                    st.json(response.json())

                else:

                    st.error(response.text)

            except requests.exceptions.ConnectionError:

                st.error(
                    "FastAPI server is not running."
                )


# =========================================================
# GENERATE REPORT PAGE
# =========================================================

elif page == "Generate Report":

    st.header("📑 Generate Research Report")

    if not st.session_state.logged_in:

        st.warning("Please login first.")
        st.stop()

    if not st.session_state.uploaded_file_names:

        st.warning(
            "Please upload at least one PDF first."
        )

        st.stop()

    st.subheader("Uploaded Documents")

    for file_name in st.session_state.uploaded_file_names:
        st.write(f"📄 {file_name}")

    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Atomic Habits vs The Power of Habit"
    )

    if st.button("Generate Report"):

        if not topic.strip():

            st.warning(
                "Enter a research topic."
            )

        else:

            with st.spinner(
                "Generating research report..."
            ):

                try:

                    response = requests.post(
                        f"{BASE_URL}/research",
                        json={
                            "topic": topic
                        }
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.session_state.research_report = (
                            data.get("report", "")
                        )
                        pdf_file = create_pdf(
                            st.session_state.research_report
                        )
                        st.download_button(
                            label="📥 Download Research Report",
                            data=pdf_file,
                            file_name="research_report.pdf",
                            mime="application/pdf"
                        )

                        st.session_state.citations = (
                            data.get("citations", [])
                        )

                        st.success(
                            "Report Generated Successfully!"
                        )

                    else:

                        st.error(response.text)

                except requests.exceptions.ConnectionError:

                    st.error(
                        "FastAPI server is not running."
                    )


    # -----------------------------------------------------
    # DISPLAY REPORT
    # -----------------------------------------------------

    if st.session_state.research_report:

        st.divider()

        st.subheader("📑 Research Report")

        st.markdown(
            st.session_state.research_report
        )

        st.subheader("🔗 Citations")

        if st.session_state.citations:

            for citation in st.session_state.citations:

                st.write(
                    "•",
                    citation
                )

        else:

            st.info(
                "No citations available."
            )


# =========================================================
# CHATBOT PAGE
# =========================================================

elif page == "Chatbot":

    # ========================================================
    # CHATBOT HEADER
    # ========================================================

    st.header("🤖 ResearchAI Chatbot")

    st.write(
        "Ask questions about your research report "
        "or have a normal conversation with ResearchAI."
    )


    # ========================================================
    # CHECK RESEARCH REPORT
    # ========================================================

    if st.session_state.research_report:

        st.success(
            "📄 Research report is available to the chatbot."
        )

    else:

        st.warning(
            "⚠️ No research report found. "
            "Generate a research report first."
        )


    # ========================================================
    # NEW CHAT BUTTON
    # ========================================================

    if st.button("➕ New Chat"):

        thread_id = generate_thread_id()

        st.session_state["thread_id"] = thread_id

        st.session_state["message_history"] = []

        add_thread(thread_id)

        st.rerun()


    # ========================================================
    # LOAD SAVED THREADS
    # ========================================================

    saved_threads = retrieve_all_threads()

    for thread_id in saved_threads:

        if thread_id not in st.session_state["chat_threads"]:

            st.session_state["chat_threads"].append(
                thread_id
            )


    # ========================================================
    # SIDEBAR CONVERSATIONS
    # ========================================================

    st.sidebar.subheader("💬 My Conversations")

    for thread_id in st.session_state["chat_threads"]:

        if st.sidebar.button(
            str(thread_id),
            key=f"thread_{thread_id}"
        ):

            st.session_state["thread_id"] = thread_id

            st.session_state["message_history"] = (
                load_conversation(thread_id)
            )

            st.rerun()


    # ========================================================
    # DISPLAY CHAT HISTORY
    # ========================================================

    for message in st.session_state["message_history"]:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )


    # ========================================================
    # CHAT INPUT
    # ========================================================

    user_input = st.chat_input(
        "Ask anything about your research..."
    )


    # ========================================================
    # USER SENDS MESSAGE
    # ========================================================

    if user_input:

        # ----------------------------------------------------
        # Display user message
        # ----------------------------------------------------

        st.session_state["message_history"].append(
            {
                "role": "user",
                "content": user_input
            }
        )

        with st.chat_message("user"):

            st.markdown(user_input)


        # ----------------------------------------------------
        # Thread configuration
        # ----------------------------------------------------

        config = {
            "configurable": {
                "thread_id":
                    st.session_state["thread_id"]
            }
        }


        # ----------------------------------------------------
        # Research report
        # ----------------------------------------------------

        research_report = (
            st.session_state.get(
                "research_report",
                ""
            )
        )


        # ----------------------------------------------------
        # Ask chatbot
        # ----------------------------------------------------

        with st.chat_message("assistant"):

            try:

                ai_message = st.write_stream(

                    message_chunk.content

                    for message_chunk, metadata

                    in chatbot.stream(

                        {
                            "messages": [
                                HumanMessage(
                                    content=user_input
                                )
                            ],

                            "research_report":
                                research_report,

                            "route":
                                ""
                        },

                        config=config,

                        stream_mode="messages"
                    )
                )


                # ------------------------------------------------
                # Save assistant response
                # ------------------------------------------------

                st.session_state[
                    "message_history"
                ].append(
                    {
                        "role": "assistant",
                        "content": ai_message
                    }
                )


            except Exception as e:

                st.error(
                    f"Chatbot error: {str(e)}"
                )