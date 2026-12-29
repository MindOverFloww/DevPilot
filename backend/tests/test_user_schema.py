from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.modules.users.schema import UserCreate, UserResponse

def test_valid_user_create_lowercases_email():
    user = UserCreate(email="DEVESHJANGID@GMAIL.com", full_name="Devesh Jangid")

    assert user.email == "deveshjangid@gmail.com"
    assert user.full_name == "Devesh Jangid"

def test_invalid_email_rejected():
    with pytest.raises(ValidationError):
        UserCreate(email="Invalid-email", full_name="Valid Name")

def test_blank_name_rejected():
    with pytest.raises(ValidationError):
        UserCreate(email="validemail@gmail.com", full_name="")

def test_name_over_100_chars_rejected():
    with pytest.raises(ValidationError):
        UserCreate(email="validemail@gmail.com", full_name="a"*101)

def test_extra_field_rajected():
    with pytest.raises(ValidationError):
        UserCreate(
            email="validEmail.gmail.com",
            full_name="valid name",
            status="active",  #type : ignore[call-arg]
        )

def test_user_response_excludes_password_hash():
    fake_db_user = SimpleNamespace(
        id = uuid4(),
        email="devesh@example.com",
        full_name="Devesh Jangid",
        status="active",
        created_at=datetime.now(timezone.utc),
        password_hash="super-secret-bcrypt-hash",
    )

    response = UserResponse.model_validate(fake_db_user)
    dumped = response.model_dump()

    assert "password_hash" not in dumped
    assert not hasattr(response, "password_hash")
    assert set(dumped.keys()) == {"id", "email", "full_name", "status", "created_at"}
