# Ludo Game API

Production-oriented FastAPI backend foundation for an online multiplayer Ludo game.

## Architecture

Routes translate HTTP requests into schema objects, services enforce business rules, repositories isolate persistence, and SQLAlchemy models represent the database. Configuration is loaded from environment variables only; secrets are never committed.

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

The API is available at `http://localhost:8000`, Swagger documentation at `/docs`, ReDoc at `/redoc`, and health check at `/api/v1/health`.

## Local development

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Run tests with `pytest`. Create a migration with `alembic revision --autogenerate -m "description"`.

## API overview

- `POST /api/v1/auth/register` creates an account.
- `POST /api/v1/auth/login` returns a JWT access token.
- `GET /api/v1/auth/me` returns the authenticated player.
- `POST /api/v1/games` creates a waiting game.
- `GET /api/v1/games` provides paginated, filterable game discovery.
- `GET /api/v1/games/{game_id}` returns a game.
- `GET /api/v1/wallet` returns balances and the ten most recent transactions.
- `GET /api/v1/wallet/history` returns paginated, searchable history, with deposit, withdraw,
  winning, game, refund, and admin category filters.
- `POST /api/v1/wallet/deposits/orders` creates a pending, gateway-neutral deposit order.
- `POST /api/v1/wallet/deposits/verify` validates Razorpay Checkout signatures; configure
  `POST /api/v1/wallet/webhooks/razorpay` for `payment.captured` and `payment.failed` events.
- `POST /api/v1/wallet/withdrawals` locks winning balance for an admin-approved withdrawal.
- `POST /api/v1/wallet/transactions` creates an idempotent deposit or withdrawal request.
- `GET /api/v1/wallet/transactions` lists the authenticated player's transactions.

Authenticated routes require `Authorization: Bearer <access_token>`. OpenAPI documents the request/response contracts and security requirements.

## Deployment notes

Use a strong, unique `SECRET_KEY`, a managed PostgreSQL database over TLS, and set `DEBUG=false` in production. Place the API behind a TLS-terminating proxy, restrict `CORS_ORIGINS` to known clients, and use a shared rate-limit backend when scaling horizontally.
