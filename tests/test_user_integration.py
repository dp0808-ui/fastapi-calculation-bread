import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from models import Base, User
from security import hash_password

DATABASE_URL = os.getenv("DATABASE_URL")
pytestmark = pytest.mark.skipif(not DATABASE_URL, reason="DATABASE_URL not set")


@pytest.fixture()
def db_session():
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        Base.metadata.drop_all(bind=engine)


def test_create_user_and_enforce_uniqueness(db_session):
    user1 = User(
        username="daniela",
        email="dpavon42@gmail.com",
        password_hash=hash_password("StrongPass123!"),
    )
    db_session.add(user1)
    db_session.commit()

    duplicate_email = User(
        username="daniela2",
        email="dpavon42@gmail.com",
        password_hash=hash_password("StrongPass123!"),
    )
    db_session.add(duplicate_email)
    with pytest.raises(IntegrityError):
        db_session.commit()