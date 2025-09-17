"""
Simple user controller
"""
from typing import List
from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from ..models.user_model import User, UserCreate, UserLogin, UserResponse
from ..services.user_service import create_user, login_user, get_user_by_id, get_all_users
from ....utils.auth_utils import get_current_user_from_token
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger

logger = get_logger("USER_CONTROLLER")
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), request: Request = None, db: Session = Depends(get_database_session)) -> User:
    """Get current user from token"""
    token = credentials.credentials
    username = get_current_user_from_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.exec(select(User).where(User.username == username)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

# Simple controller functions
def create_user_controller(user_data: UserCreate, db: Session) -> UserResponse:
    return create_user(user_data, db)

def login_user_controller(user_data: UserLogin, db: Session) -> dict:
    return login_user(user_data.email, user_data.password, db)

def get_user_by_id_controller(user_id: str, db: Session) -> UserResponse:
    user = get_user_by_id(user_id, db)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_all_users_controller(db: Session) -> List[UserResponse]:
    return get_all_users(db)