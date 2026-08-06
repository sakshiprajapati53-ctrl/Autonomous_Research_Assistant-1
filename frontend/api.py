# it will talk to fastapi and excess the details
import requests
URL = "http://127.0.0.1:8000"

def signup(name, email, password):
    return requests.post(
        f"{URL}/signup",
        json={
            "name": name,
            "email": email,
            "password": password
        }
    )

def Login(email, password):
    return requests.post(
        f"{URL}/login",
        json={
            "email": email,
            "password": password
        }
    )

def Upload_pdf(file):
    files = {
        "file": (
            file.name,
            file.getvalue(),
            "application/pdf"
        )
    }

    return requests.post(
        f"{URL}/upload",
        files=files
    )

def Generate_Research_Report(topic):
    return requests.post(
        f"{URL}/research",
        json={
            "topic": topic
        }
    )

def Download_Research_Report(topic):
    return requests.post(
        f"{URL}/report",
        json={
            "topic": topic
        }
    )