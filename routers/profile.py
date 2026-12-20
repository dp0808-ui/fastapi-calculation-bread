from fastapi import APIRouter, Depends, statcurrent_user


@router.patch("", response_model=ProfileResponse)
def patch_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_user_profile(db, current_user, payload)


@router.post("/password", status_code=status.HTTP_200_OK)
def post_password_change(
    payload: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    change_user_password(
        db,
        current_user,
        payload,
        verify_password=verify_password,
        hash_password=hash_password,
    )
    return {"message": "Password updated successfully."}
