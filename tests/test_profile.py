from types import SimpleNamespace
import pytest
from fastapi import HTTPException

from schemas.profile import PasswordChangeRequest, ProfileUpdateRequest
from services.profile import change_user_password, update_user_profile


class FakeDB:
    def __init__(self, existing_users=None):
        self.existing_users = existing_users or []
        self.committed = False

    def query(self, _model):
        return self

    def filter(self, *_args, **_kwargs):
        return self

    def first(self):
        return self.existing_users[0] if self.existing_users else None

    def add(self, _obj):
        pass

    def commit(self):
        self.committed = True

    def refresh(self, _obj):
        pass


def test_change_password_rejects_wrong_current():
    user = SimpleNamespace(id=1, hashed_password="hash_old")
    db = FakeDB()
    payload = PasswordChangeRequest(current_password="wrong", new_password="newpassword123")

    with pytest.raises(HTTPException) as exc:
        change_user_password(
            db,
            user,
            payload,
            verify_password=lambda raw, hashed: raw == hashed.replace("hash_", ""),
            hash_password=lambda raw: f"hash_{raw}",
        )
    assert exc.value.status_code == 400


def test_change_password_rotates_hash():
    user = SimpleNamespace(id=1, hashed_password="hash_old")
    db = FakeDB()
    payload = PasswordChangeRequest(current_password="old", new_password="newpassword123")

    change_user_password(
        db,
        user,
        payload,
        verify_password=lambda raw, hashed: raw == hashed.replace("hash_", ""),
        hash_password=lambda raw: f"hash_{raw}",
    )
    assert user.hashed_password == "hash_newpassword123"
    assert db.committed is True


def test_update_profile_conflict():
    user = SimpleNamespace(id=1, username="daniela", email="d@example.com")
    db = FakeDB(existing_users=[SimpleNamespace(id=2, username="taken")])
    payload = ProfileUpdateRequest(username="taken")

    with pytest.raises(HTTPException) as exc:
        update_user_profile(db, user, payload)
    assert exc.value.status_code == 409
