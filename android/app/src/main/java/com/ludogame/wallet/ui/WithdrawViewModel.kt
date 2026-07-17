package com.ludogame.wallet.ui
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.WalletDto
import com.ludogame.wallet.data.WalletRepository
import com.ludogame.wallet.data.WithdrawalDto
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import java.math.BigDecimal
import javax.inject.Inject
data class WithdrawUiState(val wallet:WalletDto?=null,val amount:String="",val bankDetails:String="",val upiId:String="",val requests:List<WithdrawalDto> = emptyList(),val loading:Boolean=true,val submitting:Boolean=false,val error:String?=null,val submitted:Boolean=false)
@HiltViewModel class WithdrawViewModel @Inject constructor(private val repository:WalletRepository):ViewModel(){
 private val _state=MutableStateFlow(WithdrawUiState());val state:StateFlow<WithdrawUiState> = _state.asStateFlow();init{load()}
 fun load(){viewModelScope.launch{_state.update{it.copy(loading=true,error=null)};runCatching{Triple(repository.wallet(),repository.withdrawals(),Unit)}.onSuccess{(w,r,_)->_state.update{it.copy(wallet=w,requests=r,loading=false)}}.onFailure{e->_state.update{it.copy(loading=false,error=e.message?:"Unable to load withdrawals")}}}}
 fun amount(v:String){if(v.matches(Regex("^\\d{0,7}(\\.\\d{0,2})?$")))_state.update{it.copy(amount=v,error=null)}};fun bank(v:String)=_state.update{it.copy(bankDetails=v,error=null)};fun upi(v:String)=_state.update{it.copy(upiId=v,error=null)}
 fun submit(){val s=_state.value;val amount=s.amount.toBigDecimalOrNull();val payoutValid=s.upiId.matches(Regex("^[A-Za-z0-9._-]{2,}@[A-Za-z]{2,}$"))||s.bankDetails.trim().length>=8;if(amount==null||amount<BigDecimal("100")){_state.update{it.copy(error="Minimum withdrawal is ₹100")};return};if(!payoutValid){_state.update{it.copy(error="Enter valid bank details or UPI ID")};return};viewModelScope.launch{_state.update{it.copy(submitting=true,error=null)};runCatching{repository.createWithdrawal(amount.setScale(2).toPlainString())}.onSuccess{request->_state.update{it.copy(submitting=false,submitted=true,requests=listOf(request)+it.requests,amount="")}}.onFailure{e->_state.update{it.copy(submitting=false,error=e.message?:"Unable to submit withdrawal")}}}}
}
