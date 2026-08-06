from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from passlib.context import CryptContext
import json
from routers.upload import router as upload_router
from routers.research import router as research_router
from service.llm import generate_response
from routers.report import router as report_router


app = FastAPI(
    title="Autonomous Research Assistant"
)

# Routers
app.include_router(upload_router)
app.include_router(research_router)
app.include_router(report_router)

# Password hashing

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# Basic Routes

@app.get("/")
def home():
    return {
        "message": "Autonomous Research Assistant API"
    }


@app.get("/about")
def about():
    return {
        "project": "Autonomous Research Assistant"
    }


# Simple LLM Test

class Query(BaseModel):
    question: str

@app.post("/ask")
def ask_llm(query: Query):

    answer = generate_response(
        query.question
    )

    return {
        "answer": answer
    }


# Signup

class UserSignup(BaseModel):
    name: str
    email: str
    password: str

@app.post(
    "/signup",
    status_code=status.HTTP_201_CREATED
)
def signup(user: UserSignup):
    file_path = "user.json"

    try:
        with open(file_path, "r") as f:
            data = json.load(f)

    except (
        FileNotFoundError,
        json.JSONDecodeError
    ):
        data = {
            "user": []
        }

    # Check existing user

    for existing_user in data["user"]:
        if existing_user["email"] == user.email:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    hashed_password = pwd_context.hash(
        user.password
    )

    data["user"].append(
        {
            "name": user.name,
            "email": user.email,
            "password": hashed_password
        }
    )

    with open(file_path, "w") as f:
        json.dump(
            data,
            f,
            indent=4
        )

    return {
        "message": "User created successfully"
    }

# Login

class UserLogin(BaseModel):
    email: str
    password: str

@app.post("/login")
def Login(data: UserLogin):
    file_path = "user.json"

    try:
        with open(file_path,"r") as f:
            users = json.load(f)

    except (
        FileNotFoundError,
        json.JSONDecodeError
    ):

        raise HTTPException(
            status_code=404,
            detail="No users found"
        )

    for user in users["user"]:
        if user["email"] == data.email:

            if pwd_context.verify(
                data.password,
                user["password"]
            ):

                return {
                    "message": "Login Successful",
                    "email": data.email
                }

            raise HTTPException(
                status_code=401,
                detail="Invalid password"
            )

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )