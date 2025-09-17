"""
Simple auth routes
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from typing import List
from sqlmodel import Session

from ..models.user_model import UserCreate, UserLogin, UserResponse, User
from ..controllers.user_controller import (
    get_current_user,
    create_user_controller,
    login_user_controller,
    get_user_by_id_controller,
    get_all_users_controller
)
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger

logger = get_logger("AUTH_ROUTES")
router = APIRouter(prefix="/auth", tags=["Auth"])



@router.post("/signup", response_model=UserResponse)
async def signup(user_data: UserCreate, request: Request, db: Session = Depends(get_database_session)):
    """Create new user"""
    return create_user_controller(user_data, db)

@router.post("/login")
async def login(user_data: UserLogin, request: Request, db: Session = Depends(get_database_session)):
    """Login user"""
    return login_user_controller(user_data, db)

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

@router.get("/users", response_model=List[UserResponse])
async def get_users(current_user: User = Depends(get_current_user), request: Request = None, db: Session = Depends(get_database_session)):
    """Get all users"""
    return get_all_users_controller(db)

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, current_user: User = Depends(get_current_user), request: Request = None, db: Session = Depends(get_database_session)):
    """Get user by ID"""
    return get_user_by_id_controller(user_id, db) 