from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4

# Main User table
class User(SQLModel, table=True):
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)
    full_name: str
    password: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Request models
class UserCreate(SQLModel):
    email: str
    username: str
    full_name: str
    password: str

class UserLogin(SQLModel):
    email: str
    password: str

# Response model (no password)
class UserResponse(SQLModel):
    id: UUID
    email: str
    username: str
    full_name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
