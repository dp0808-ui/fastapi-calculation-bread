from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models import User
from schemas.profile import PasswordChangeRequest, ProfileUpdateRequest


def update_user_profile(
    db: Session,
    user: User,
    payload: ProfileUpdateRequest,
    *,
    commit: bool = True,
) -> User:
    if payload.username is not None and payload.username != user.username:
        exists = (
            db.query(User)
            .filter(User.username == payload.username, User.id != user.id)
            .first()
        )
        if exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username is already taken.",
            )
        user.username = payload.username

    if payload.email is not None and payload.email != user.email:
        exists = (
            db.query(User)
            .filter(User.email == payload.email, User.id != user.id)
            .first()
        )
        if exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already in use.",
            )
        user.email = payload.email

    db.add(user)
    if commit:
        db.commit()
        db.refresh(user)
    return user


def change_user_password(
    db: Session,
    user: User,
    payload: PasswordChangeRequest,
    verify_password,
    hash_password,
    *,
    commit: bool = True,
) -> None:
    if not verify_password(payload.current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    if verify_password(payload.new_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password.",
        )

    user.hashed_password = hash_password(payload.new_password)
    db.add(user)
    if commit:
        db.commit()
