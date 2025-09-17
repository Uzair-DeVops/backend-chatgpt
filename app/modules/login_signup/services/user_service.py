"""
Simple user service
"""
from typing import Optional, List
from uuid import UUID
from sqlmodel import Session, select
from fastapi import HTTPException, status

from ..models.user_model import User, UserCreate, UserResponse
from ....utils.auth_utils import get_password_hash, verify_password, create_access_token
from ....utils.my_logger import get_logger

logger = get_logger("USER_SERVICE")

def create_user(user_data: UserCreate, db: Session) -> UserResponse:
    """Create a new user"""
    # Check if email exists
    if db.exec(select(User).where(User.email == user_data.email)).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # Check if username exists
    if db.exec(select(User).where(User.username == user_data.username)).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Create user
    user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        password=get_password_hash(user_data.password)
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    logger.info(f"User created: {user.email}")
    return _to_response(user)

def login_user(email: str, password: str, db: Session) -> dict:
    """Login user and return token"""
    # Find user
    user = db.exec(select(User).where(User.email == email)).first()
    if not user or not verify_password(password, user.password) or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    token = create_access_token(data={"sub": user.username})
    
    logger.info(f"User logged in: {user.email}")
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _to_response(user)
    }


def get_user_by_id(user_id: str, db: Session) -> Optional[UserResponse]:
    """Get user by ID"""
    try:
        user = db.exec(select(User).where(User.id == UUID(user_id))).first()
        return _to_response(user) if user else None
    except:
        return None

def get_all_users(db: Session) -> List[UserResponse]:
    """Get all users"""
    users = db.exec(select(User)).all()
    return [_to_response(user) for user in users]

def _to_response(user: User) -> UserResponse:
    """Convert User to UserResponse"""
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at
    )
