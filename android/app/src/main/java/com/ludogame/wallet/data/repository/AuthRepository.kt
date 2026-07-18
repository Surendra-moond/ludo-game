package com.ludogame.wallet.data.repository

import com.ludogame.wallet.data.AuthTokenStore
import com.ludogame.wallet.data.RefreshTokenRequest
import com.ludogame.wallet.data.SendOtpRequest
import com.ludogame.wallet.data.VerifyOtpRequest
import com.ludogame.wallet.data.WalletApi
import com.ludogame.wallet.data.local.AuthPreferences
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthRepository @Inject constructor(
    private val api: WalletApi,
    private val authPreferences: AuthPreferences,
    private val authTokenStore: AuthTokenStore
) {
    val isLoggedIn: Flow<Boolean> = authPreferences.jwtToken.map { token ->
        !token.isNullOrBlank()
    }

    suspend fun sendOtp(phoneNumber: String): Result<Unit> {
        return try {
            api.sendOtp(SendOtpRequest(phone_number = phoneNumber))
            Result.success(Unit)
        } catch (throwable: Throwable) {
            Result.failure(throwable)
        }
    }

    suspend fun verifyOtp(phoneNumber: String, code: String): Result<Unit> {
        return try {
            val response = api.verifyOtp(VerifyOtpRequest(phone_number = phoneNumber, code = code))
            authPreferences.saveTokens(response.access_token, response.refresh_token)
            authTokenStore.saveTokens(response.access_token, response.refresh_token)
            Result.success(Unit)
        } catch (throwable: Throwable) {
            Result.failure(throwable)
        }
    }

    suspend fun refreshAccessToken(): Result<Unit> {
        val refreshToken = authTokenStore.refreshToken() ?: return Result.failure(IllegalStateException("Refresh token is missing"))
        return try {
            val response = api.refreshToken(RefreshTokenRequest(refresh_token = refreshToken))
            authPreferences.saveTokens(response.access_token, response.refresh_token)
            authTokenStore.saveTokens(response.access_token, response.refresh_token)
            Result.success(Unit)
        } catch (throwable: Throwable) {
            Result.failure(throwable)
        }
    }
}
