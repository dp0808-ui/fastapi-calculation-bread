import pytest
from pydantic import ValidationError
from schemas import UserCreate, UserRead
from security import hash_password, verify_password


def test_password_hashing_and_verification():
    hashed = hash_password("SecretPass123!")
    assert hashed != "SecretPass123!"
    assert verify_password("SecretPass123!", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(username="daniela", email="not-an-email", password="SecretPass123!")


def test_user_read_omits_password_hash():
    fields = UserRead.model_fields
    assert "password_hash" not in fields
    assert "password" not in fields