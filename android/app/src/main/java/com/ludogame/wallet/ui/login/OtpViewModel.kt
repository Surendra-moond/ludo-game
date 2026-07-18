package com.ludogame.wallet.ui.login

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.repository.AuthRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class OtpViewModel @Inject constructor(
    private val authRepository: AuthRepository,
    savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val phoneNumber: String = savedStateHandle.get<String>("phone") ?: ""

    private val _uiState = MutableStateFlow(
        OtpUiState(
            phoneNumber = phoneNumber,
            timerSeconds = 60
        )
    )
    val uiState = _uiState.asStateFlow()

    private val _eventFlow = MutableSharedFlow<OtpUiEvent>()
    val eventFlow: SharedFlow<OtpUiEvent> = _eventFlow.asSharedFlow()

    private var countdownJob: Job? = null

    init {
        startCountdown()
    }

    fun onOtpChanged(value: String) {
        val digits = value.filter { it.isDigit() }.take(6)
        _uiState.value = _uiState.value.copy(otp = digits, errorMessage = null)
        if (digits.length == 6) {
            verifyOtp(digits)
        }
    }

    fun onVerifyClicked() {
        val otp = _uiState.value.otp
        if (otp.length == 6) {
            verifyOtp(otp)
        } else {
            _uiState.value = _uiState.value.copy(errorMessage = "Enter the 6 digit code sent to your phone.")
        }
    }

    fun onResendClicked() {
        if (_uiState.value.isResendLoading || _uiState.value.timerSeconds > 0) return

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isResendLoading = true, errorMessage = null)
            when (val result = authRepository.sendOtp(phoneNumber)) {
                is Result.Success -> {
                    _uiState.value = _uiState.value.copy(isResendLoading = false)
                    restartCountdown()
                }
                is Result.Failure -> {
                    _uiState.value = _uiState.value.copy(
                        isResendLoading = false,
                        errorMessage = result.exceptionOrNull()?.message ?: "Unable to resend OTP."
                    )
                }
            }
        }
    }

    private fun startCountdown(seconds: Int = 60) {
        countdownJob?.cancel()
        _uiState.value = _uiState.value.copy(timerSeconds = seconds)
        countdownJob = viewModelScope.launch {
            while (_uiState.value.timerSeconds > 0) {
                delay(1000)
                _uiState.value = _uiState.value.copy(timerSeconds = _uiState.value.timerSeconds - 1)
            }
        }
    }

    private fun restartCountdown() {
        startCountdown(60)
    }

    private fun verifyOtp(code: String) {
        if (_uiState.value.isLoading) return

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
            when (val result = authRepository.verifyOtp(phoneNumber, code)) {
                is Result.Success -> {
                    _uiState.value = _uiState.value.copy(isLoading = false)
                    _eventFlow.emit(OtpUiEvent.NavigateToHome)
                }
                is Result.Failure -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        errorMessage = result.exceptionOrNull()?.message ?: "OTP verification failed."
                    )
                }
            }
        }
    }
}

sealed class OtpUiEvent {
    object NavigateToHome : OtpUiEvent()
}

data class OtpUiState(
    val phoneNumber: String = "",
    val otp: String = "",
    val isLoading: Boolean = false,
    val isResendLoading: Boolean = false,
    val timerSeconds: Int = 60,
    val errorMessage: String? = null
)
