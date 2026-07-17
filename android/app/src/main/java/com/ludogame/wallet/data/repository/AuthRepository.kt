package com.ludogame.wallet.data.repository

import com.ludogame.wallet.data.local.AuthPreferences
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthRepository @Inject constructor(
    private val authPreferences: AuthPreferences
) {
    val isLoggedIn: Flow<Boolean> = authPreferences.jwtToken.map { token ->
        !token.isNullOrBlank()
    }
}
