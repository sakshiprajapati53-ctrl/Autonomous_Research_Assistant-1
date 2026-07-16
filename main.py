from fastapi import FastAPI,HTTPException,status
from pydantic import BaseModel
import json
from passlib.context import CryptContext

app = FastAPI()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@app.get("/")
def home():
    return {"message": "hello"}

@app.get("/about")
def about():
    return {"project":"Autonomous Research Assistant"}

class UserSignup(BaseModel):
    name: str
    email: str
    password: str

@app.post("/singup",status_code=status.HTTP_201_CREATED)
def singup(user : UserSignup):
    file_path = "user.json"

    # Read existing users
    try:
        with open(file_path, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No users found"
        )

    # Check if email already exists
    for existing_user in data["user"]:
        if existing_user["email"] == user.email:
            if pwd_context.verify(data.password, user["password"]):
                return {
                    "message": "Login Successful",
                    "email": data.email
                }
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )


    # Add new user
    data["user"].append({
        "name": user.name,
        "email": user.email,
        "password": user.password   # Later, replace this with a hashed password
    })

    # Write updated data back to the file
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)

    return {"message": "User created successfully"}


class Login(BaseModel):
    email: str
    password: str


@app.post("/login")
def login(data: Login):

    return {
        "message": "Login Successful",
        "email": data.email
    }



