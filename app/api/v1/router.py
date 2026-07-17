from fastapi import APIRouter
from app.api.v1.routes import admin_kyc, admin_wallet, auth, games, health, wallet, withdrawals

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(games.router, prefix="/games", tags=["games"])
api_router.include_router(wallet.router, prefix="/wallet", tags=["wallet"])
api_router.include_router(withdrawals.router, prefix="/wallet/withdrawals", tags=["withdrawals"])
api_router.include_router(withdrawals.admin_router, prefix="/admin/wallet", tags=["admin — withdrawals"])
api_router.include_router(admin_wallet.router, prefix="/admin/wallet", tags=["admin — wallet"])
api_router.include_router(admin_kyc.router, prefix="/admin/kyc", tags=["admin — KYC"])
