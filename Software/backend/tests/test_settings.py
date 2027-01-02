import secrets

import pytest
from pydantic import ValidationError

from app.config.settings import Settings


@pytest.mark.parametrize("value", [None, "", "short", " " * 32])
def test_requires_signing_key(monkeypatch, value):
    monkeypatch.delenv("BINGO_JWT_SECRET")
    if value is not None:
        monkeypatch.setenv("BINGO_JWT_SECRET", value)
    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)
    assert "jwt_secret" in str(error.value)


def test_signing_key_is_private(monkeypatch):
    key = secrets.token_urlsafe(32)
    monkeypatch.setenv("BINGO_JWT_SECRET", key)
    config = Settings(_env_file=None)
    assert config.jwt_secret == key
    assert key not in repr(config)
