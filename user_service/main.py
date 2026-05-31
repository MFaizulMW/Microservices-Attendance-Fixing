from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid

app = FastAPI(title="User Service", version="1.0.0")

users_db: dict = {}


class UserRegister(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str


@app.post("/users/register", response_model=UserResponse, status_code=201)
def register_user(user: UserRegister):
    for u in users_db.values():
        if u["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")

    user_id = str(uuid.uuid4())
    users_db[user_id] = {
        "id": user_id,
        "name": user.name,
        "email": user.email,
        "password": user.password,
    }
    return UserResponse(id=user_id, name=user.name, email=user.email)


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: str):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    u = users_db[user_id]
    return UserResponse(id=u["id"], name=u["name"], email=u["email"])


@app.get("/health")
def health():
    return {"status": "ok", "service": "user-service", "port": 8001}
