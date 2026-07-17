import jwt
from app.core.security import JWT_ALGORITHM, create_access_token, hash_password, verify_password


def test_password_hash_round_trip() -> None:
    password_hash = hash_password("correct horse battery staple")
    assert verify_password("correct horse battery staple", password_hash)
    assert not verify_password("incorrect password", password_hash)


def test_access_token_contains_subject() -> None:
    token = create_access_token("user-id")
    assert jwt.decode(token, options={"verify_signature": False}, algorithms=[JWT_ALGORITHM])["sub"] == "user-id"
