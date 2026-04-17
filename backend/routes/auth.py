"""Authentication routes: register and login."""
from fastapi import APIRouter, HTTPException, Depends
from models.user import UserRegister, UserLogin, UserResponse, TokenResponse
from middleware.auth import hash_password, verify_password, create_access_token, get_current_user
from database import get_db

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(user_data: UserRegister):
    db = get_db()
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(user_data.password)
    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "password": hashed,
        "role": user_data.role.value,
        "age": user_data.age,
        "gender": user_data.gender,
    }
    result = await db.users.insert_one(user_doc)
    user_id = str(result.inserted_id)
    token = create_access_token({"sub": user_id, "role": user_data.role.value})

    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user_id, name=user_data.name, email=user_data.email,
            role=user_data.role.value, age=user_data.age, gender=user_data.gender,
        )
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    db = get_db()
    user = await db.users.find_one({"email": credentials.email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    user_id = str(user["_id"])
    token = create_access_token({"sub": user_id, "role": user["role"]})

    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user_id, name=user["name"], email=user["email"],
            role=user["role"], age=user.get("age"), gender=user.get("gender"),
        )
    )


@router.get("/profile")
async def get_profile(user: dict = Depends(get_current_user)):
    return UserResponse(
        id=user["id"], name=user["name"], email=user["email"],
        role=user["role"], age=user.get("age"), gender=user.get("gender"),
    )
