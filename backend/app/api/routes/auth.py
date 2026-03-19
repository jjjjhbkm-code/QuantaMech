from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import secrets
import json
from pathlib import Path

router   = APIRouter()
USERS_DB = Path(__file__).parent.parent.parent.parent.parent / "data" / "users.json"
USERS_DB.parent.mkdir(parents=True, exist_ok=True)


def load_users() -> dict:
    if not USERS_DB.exists():
        return {}
    with open(USERS_DB) as f:
        return json.load(f)


def save_users(users: dict):
    with open(USERS_DB, "w") as f:
        json.dump(users, f, indent=2)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def create_token(username: str) -> str:
    return hashlib.sha256(
        f"{username}{secrets.token_hex(16)}".encode()
    ).hexdigest()


class RegisterInput(BaseModel):
    username: str
    email:    str
    password: str


class LoginInput(BaseModel):
    username: str
    password: str


@router.post("/register")
async def register(data: RegisterInput):
    users = load_users()

    if data.username in users:
        raise HTTPException(status_code=400, detail="Username already exists")

    if len(data.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    users[data.username] = {
        "username":   data.username,
        "email":      data.email,
        "password":   hash_password(data.password),
        "created_at": datetime.utcnow().isoformat(),
        "role":       "user"
    }

    save_users(users)

    return {
        "message":  "Account created successfully!",
        "username": data.username,
        "status":   "success"
    }


@router.post("/login")
async def login(data: LoginInput):
    users = load_users()

    if data.username not in users:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    user = users[data.username]
    if user["password"] != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_token(data.username)

    # Save token
    user["token"]      = token
    user["last_login"] = datetime.utcnow().isoformat()
    save_users(users)

    return {
        "access_token": token,
        "username":     data.username,
        "email":        user["email"],
        "status":       "success"
    }


@router.get("/me")
async def get_me(token: str):
    users = load_users()
    for username, user in users.items():
        if user.get("token") == token:
            return {
                "username":   user["username"],
                "email":      user["email"],
                "created_at": user["created_at"],
                "role":       user["role"]
            }
    raise HTTPException(status_code=401, detail="Invalid token")


@router.post("/logout")
async def logout(token: str):
    users = load_users()
    for username, user in users.items():
        if user.get("token") == token:
            user["token"] = None
            save_users(users)
            return {"message": "Logged out successfully"}
    raise HTTPException(status_code=401, detail="Invalid token")