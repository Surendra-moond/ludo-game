package com.ludogame.wallet.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.DepositOrderDto
import com.ludogame.wallet.data.WalletRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.math.BigDecimal
import javax.inject.Inject

sealed interface AddMoneyPhase {
    data object Entry : AddMoneyPhase
    data object CreatingOrder : AddMoneyPhase
    data class AwaitingPayment(val order: DepositOrderDto) : AddMoneyPhase
    data class Success(val order: DepositOrderDto) : AddMoneyPhase
    data class Failed(val message: String) : AddMoneyPhase
}

data class AddMoneyUiState(val amount: String = "", val phase: AddMoneyPhase = AddMoneyPhase.Entry)

@HiltViewModel
class AddMoneyViewModel @Inject constructor(private val repo: WalletRepository) : ViewModel() {
    private val _state = MutableStateFlow(AddMoneyUiState())
    val state: StateFlow<AddMoneyUiState> = _state.asStateFlow()

    fun setAmount(value: String) {
        if (value.matches(Regex("^\\d{0,7}(\\.\\d{0,2})?$"))) {
            _state.update { it.copy(amount = value, phase = AddMoneyPhase.Entry) }
        }
    }

    fun continuePayment() {
        val amount = _state.value.amount.toBigDecimalOrNull()
        if (amount == null || amount <= BigDecimal.ZERO) {
            _state.update { it.copy(phase = AddMoneyPhase.Failed("Enter a valid amount")) }
            return
        }
        viewModelScope.launch {
            _state.update { it.copy(phase = AddMoneyPhase.CreatingOrder) }
            runCatching {
                repo.createDepositOrder(amount.setScale(2).toPlainString())
            }.onSuccess { order ->
                _state.update { it.copy(phase = AddMoneyPhase.AwaitingPayment(order)) }
            }.onFailure { e ->
                _state.update {
                    it.copy(phase = AddMoneyPhase.Failed(e.message ?: "Unable to create payment order"))
                }
            }
        }
    }

    fun paymentSucceeded() {
        val order = (_state.value.phase as? AddMoneyPhase.AwaitingPayment)?.order ?: return
        _state.update { it.copy(phase = AddMoneyPhase.Success(order)) }
    }

    fun paymentFailed(message: String) {
        _state.update { it.copy(phase = AddMoneyPhase.Failed(message)) }
    }

    fun tryAgain() {
        _state.update { it.copy(phase = AddMoneyPhase.Entry) }
    }
}
