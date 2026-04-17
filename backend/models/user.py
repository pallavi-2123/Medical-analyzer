"""User models for registration, login, and responses."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from enum import Enum


class UserRole(str, Enum):
    PATIENT = "patient"
    DOCTOR = "doctor"


class UserRegister(BaseModel):
    """Registration request model."""
    name: str = Field(..., min_length=2, max_length=100, description="Full name")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., min_length=6, max_length=128, description="Password")
    role: UserRole = Field(..., description="User role: patient or doctor")
    age: Optional[int] = Field(None, ge=1, le=150, description="Age")
    gender: Optional[str] = Field(None, pattern="^(male|female|other)$", description="Gender")


class UserLogin(BaseModel):
    """Login request model."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response model (excludes password)."""
    id: str
    name: str
    email: str
    role: str
    age: Optional[int] = None
    gender: Optional[str] = None


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
