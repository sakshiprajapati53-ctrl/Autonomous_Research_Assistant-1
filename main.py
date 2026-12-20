
import json
import re

from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from passlib.context import CryptContext

from routers.upload import router as upload_router
from routers.research import router as research_router
from routers.report import router as report_router

from service.llm import invoke_llm


app = FastAPI(
    title="Autonomous Research Assistant",
    description="AI-powered autonomous multi-agent research system",
    version="1.0.0"
)


# Register routers
app.include_router(upload_router, tags=["Upload"])
app.include_router(research_router, tags=["Research"])
app.include_router(report_router, tags=["Report"])


# User storage
BASE_DIR = Path(__file__).resolve().parent
USER_FILE = BASE_DIR / "user.json"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def load_users():
    """Load registered users from JSON."""

    if not USER_FILE.exists():
        return {"user": []}

    try:
        with open(USER_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict) or not isinstance(data.get("user"), list):
            raise ValueError("Invalid user database structure.")

        return data

    except (json.JSONDecodeError, ValueError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"User database is invalid: {e}"
        )


def save_users(data):
    """Save users to JSON."""

    with open(USER_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# Basic routes

@app.get("/")
def home():
    return {
        "message": "Autonomous Research Assistant API",
        "status": "running"
    }


@app.get("/about")
def about():
    return {
        "project": "Autonomous Research Assistant",
        "version": "1.0.0",
        "architecture": "Multi-Agent Research System"
    }


# LLM test endpoint

class Query(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=5000
    )


@app.post("/ask", tags=["LLM"])
def ask_llm(query: Query):

    try:
        response = invoke_llm(
            "research",
            query.question.strip()
        )

        return {
            "question": query.question,
            "answer": response.content
        }

    except Exception as e:
        print(f"[ASK API ERROR] {e}")

        raise HTTPException(
            status_code=502,
            detail="LLM service is currently unavailable."
        )


# Signup

class UserSignup(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=72)


@app.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"]
)
def signup(user: UserSignup):

    email = user.email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid email address."
        )

    if len(user.password.encode("utf-8")) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password must not exceed 72 bytes."
        )

    data = load_users()

    for existing_user in data["user"]:
        if existing_user.get("email", "").lower() == email:
            raise HTTPException(
                status_code=409,
                detail="Email already exists."
            )

    hashed_password = pwd_context.hash(user.password)

    data["user"].append({
        "name": user.name.strip(),
        "email": email,
        "password": hashed_password
    })

    try:
        save_users(data)

    except OSError as e:
        print(f"[SIGNUP ERROR] {e}")

        raise HTTPException(
            status_code=500,
            detail="Unable to create user."
        )

    return {
        "message": "User created successfully.",
        "email": email
    }


# Login

class UserLogin(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=72)


@app.post("/login", tags=["Authentication"])
def login(data: UserLogin):

    email = data.email.strip().lower()

    users = load_users()

    for user in users["user"]:

        if user.get("email", "").lower() == email:

            if pwd_context.verify(
                data.password,
                user.get("password", "")
            ):
                return {
                    "message": "Login successful.",
                    "email": email
                }

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

    raise HTTPException(
        status_code=401,
        detail="Invalid email or password."
    )
