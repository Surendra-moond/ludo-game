package com.ludogame.wallet.ui.login

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.repository.AuthRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class LoginViewModel @Inject constructor(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState = _uiState.asStateFlow()

    private val _eventFlow = MutableSharedFlow<LoginUiEvent>()
    val eventFlow: SharedFlow<LoginUiEvent> = _eventFlow.asSharedFlow()

    fun onPhoneNumberChanged(value: String) {
        val digits = value.filter { it.isDigit() }
        _uiState.value = _uiState.value.copy(
            phoneNumber = digits,
            errorMessage = null
        )
    }

    fun onCountrySelected(country: Country) {
        _uiState.value = _uiState.value.copy(
            selectedCountry = country,
            errorMessage = null,
            isCountryDropdownExpanded = false
        )
    }

    fun onCountryDropdownToggled() {
        _uiState.value = _uiState.value.copy(
            isCountryDropdownExpanded = !_uiState.value.isCountryDropdownExpanded
        )
    }

    fun onContinueClicked() {
        if (_uiState.value.isLoading || _uiState.value.isGoogleLoading) return

        val phoneNumber = _uiState.value.phoneNumber.trim()
        val selectedCountry = _uiState.value.selectedCountry

        val error = validatePhoneNumber(phoneNumber, selectedCountry)
        if (error != null) {
            _uiState.value = _uiState.value.copy(errorMessage = error)
            return
        }

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
            val fullNumber = selectedCountry.code + phoneNumber
            val result = authRepository.sendOtp(fullNumber)
            if (result.isSuccess) {
                _uiState.value = _uiState.value.copy(isLoading = false)
                _eventFlow.emit(LoginUiEvent.NavigateToOtp(fullNumber))
            } else {
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    errorMessage = result.exceptionOrNull()?.message ?: "Unable to send OTP."
                )
            }
        }
    }

    fun onGoogleSignInClicked() {
        if (_uiState.value.isLoading || _uiState.value.isGoogleLoading) return

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isGoogleLoading = true, errorMessage = null)
            delay(1000)
            val result = authRepository.signInWithGoogle()
            if (result.isSuccess) {
                _eventFlow.emit(LoginUiEvent.NavigateToHome)
            } else {
                _uiState.value = _uiState.value.copy(
                    isGoogleLoading = false,
                    errorMessage = result.exceptionOrNull()?.message ?: "Google sign-in failed."
                )
            }
        }
    }

    private fun validatePhoneNumber(phoneNumber: String, country: Country): String? {
        if (phoneNumber.isBlank()) {
            return "Enter your phone number to continue."
        }
        if (country.code != "+91") {
            return "Only Indian phone numbers are supported right now."
        }
        if (phoneNumber.length != 10) {
            return "Please enter a 10-digit Indian phone number."
        }
        if (!phoneNumber.all { it.isDigit() }) {
            return "Phone number can only contain digits."
        }
        return null
    }
}

sealed class LoginUiEvent {
    object NavigateToHome : LoginUiEvent()
    data class NavigateToOtp(val phoneNumber: String) : LoginUiEvent()
}

data class Country(val name: String, val code: String, val flag: String)

data class LoginUiState(
    val phoneNumber: String = "",
    val selectedCountry: Country = Country("India", "+91", "🇮🇳"),
    val isCountryDropdownExpanded: Boolean = false,
    val isLoading: Boolean = false,
    val isGoogleLoading: Boolean = false,
    val errorMessage: String? = null
) {
    val isContinueEnabled: Boolean
        get() = !isLoading && !isGoogleLoading && phoneNumber.length == 10 && selectedCountry.code == "+91"
}
