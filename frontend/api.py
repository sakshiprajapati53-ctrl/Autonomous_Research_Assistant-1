
import os
import requests

# FastAPI backend URL
BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

TIMEOUT = 300


def signup(name, email, password):
    return requests.post(
        f"{BASE_URL}/signup",
        json={
            "name": name,
            "email": email,
            "password": password
        },
        timeout=TIMEOUT
    )


def login(email, password):
    return requests.post(
        f"{BASE_URL}/login",
        json={
            "email": email,
            "password": password
        },
        timeout=TIMEOUT
    )


# Compatibility with your old function name
def Login(email, password):
    return login(email, password)


def Upload_pdf(uploaded_files):
    """
    Upload one or multiple Streamlit UploadedFile objects.
    Backend expects the multipart field name: files
    """
    if not isinstance(uploaded_files, (list, tuple)):
        uploaded_files = [uploaded_files]

    files_payload = []

    for file in uploaded_files:
        if file is None:
            continue

        files_payload.append(
            (
                "files",
                (
                    file.name,
                    file.getvalue(),
                    "application/pdf"
                )
            )
        )

    if not files_payload:
        raise ValueError("Please select at least one PDF file.")

    return requests.post(
        f"{BASE_URL}/upload",
        files=files_payload,
        timeout=TIMEOUT
    )


def Generate_Research_Report(topic):
    return requests.post(
        f"{BASE_URL}/research",
        json={"topic": topic},
        timeout=TIMEOUT
    )


def Download_Research_Report(topic):
    return requests.post(
        f"{BASE_URL}/report",
        json={"topic": topic},
        timeout=TIMEOUT
    )


def ask_question(question):
    return requests.post(
        f"{BASE_URL}/ask",
        json={"question": question},
        timeout=TIMEOUT
    )
