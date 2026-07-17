import pytest
from pydantic import ValidationError
from app.schemas.auth import UserCreate
from app.schemas.game import GameCreate


def test_registration_normalizes_email() -> None:
    user = UserCreate(email=" Player@Example.com ", username="player_one", password="a-secure-password")
    assert user.email == "player@example.com"


@pytest.mark.parametrize("payload", [{"email": "invalid", "username": "no spaces", "password": "short"}, {"email": "a@b.com", "username": "ab", "password": "long-enough-password"}])
def test_registration_rejects_invalid_input(payload: dict[str, str]) -> None:
    with pytest.raises(ValidationError):
        UserCreate(**payload)


def test_game_rejects_invalid_player_count() -> None:
    with pytest.raises(ValidationError):
        GameCreate(name="Match", max_players=5)
