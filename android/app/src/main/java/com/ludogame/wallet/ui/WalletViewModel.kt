package com.ludogame.wallet.ui
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.*
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import javax.inject.Inject
data class WalletUiState(val wallet:WalletDto?=null,val history:List<TransactionDto> = emptyList(),val loading:Boolean=true,val refreshing:Boolean=false,val error:String?=null)
@HiltViewModel class WalletViewModel @Inject constructor(private val repo:WalletRepository):ViewModel(){
 private val _state=MutableStateFlow(WalletUiState()); val state:StateFlow<WalletUiState> = _state.asStateFlow()
 init{refresh()}
 fun refresh(){viewModelScope.launch { val initial=_state.value.wallet==null; _state.update{it.copy(loading=initial,refreshing=!initial,error=null)}; runCatching{repo.wallet() to repo.history()}.onSuccess{(w,h)->_state.value=WalletUiState(wallet=w,history=h)}.onFailure{e->_state.update{it.copy(loading=false,refreshing=false,error=e.message?:"Unable to load wallet")}} }}
}
