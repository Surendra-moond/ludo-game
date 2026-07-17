package com.ludogame.wallet.ui
import android.net.Uri
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ludogame.wallet.data.*
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import javax.inject.Inject
data class KycItemState(val uri:Uri?=null,val progress:Boolean=false,val result:KycResult=KycResult(KycStatus.NOT_SUBMITTED))
data class KycUiState(val pan:KycItemState=KycItemState(),val aadhaar:KycItemState=KycItemState(),val selfie:KycItemState=KycItemState())
@HiltViewModel class KycViewModel @Inject constructor(private val repository:KycRepository):ViewModel(){private val _state=MutableStateFlow(KycUiState());val state=_state.asStateFlow()
 fun upload(type:KycDocument,uri:Uri){set(type){it.copy(uri=uri,progress=true,result=KycResult(KycStatus.PENDING))};viewModelScope.launch{runCatching{repository.upload(type,uri)}.onSuccess{r->set(type){it.copy(progress=false,result=r)}}.onFailure{e->set(type){it.copy(progress=false,result=KycResult(KycStatus.REJECTED,e.message?:"Upload failed. Please retry."))}}}}
 private fun set(type:KycDocument,transform:(KycItemState)->KycItemState){_state.update{when(type){KycDocument.PAN->it.copy(pan=transform(it.pan));KycDocument.AADHAAR->it.copy(aadhaar=transform(it.aadhaar));KycDocument.SELFIE->it.copy(selfie=transform(it.selfie))}}}
}
