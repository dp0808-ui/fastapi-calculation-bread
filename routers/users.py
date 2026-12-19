import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth import create_access_token, hash_password, verify_password
from database import get_db
from models import User
from schemas import TokenResponse, UserAuthRequest

router = APIRouter(tags=["auth"])


def _register_user(payload: UserAuthRequest, db: Session) -> TokenResponse:
    email = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )

    base_username = email.split("@", 1)[0][:20] or "user"
    username = f"{base_username}_{uuid.uuid4().hex[:6]}"

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=token, message="Registration successful")


def _login_user(payload: UserAuthRequest, db: Session) -> TokenResponse:
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=token, message="Login successful")


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserAuthRequest, db: Session = Depends(get_db)):
    return _register_user(payload, db)


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(payload: UserAuthRequest, db: Session = Depends(get_db)):
    return _login_user(payload, db)


@router.post("/users/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def users_register(payload: UserAuthRequest, db: Session = Depends(get_db)):
    return _register_user(payload, db)


@router.post("/users/login", response_model=TokenResponse, status_code=status.HTTP_200_OK, include_in_schema=False)
def users_login(payload: UserAuthRequest, db: Session = Depends(get_db)):
    return _login_user(payload, db)
