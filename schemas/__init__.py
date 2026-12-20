from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from auth import get_current_user, hash_password, verify_password
from database import get_db
from models import User
from schemas.profile import (
    PasswordChangeRequest,
    ProfileResponse,
    ProfileUpdateRequest,
)
from services.profile import change_user_password, update_user_profile

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_modlocation(
    "_root_schemas",
    Path(__file__).resolve().parent.parent / "schemas.py",
)
_root_schemas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_root_schemas)

for _name in dir(_root_schemas):
    if not _name.startswith("_"):
        globals()[_name] = getattr(_root_schemas, _name)
