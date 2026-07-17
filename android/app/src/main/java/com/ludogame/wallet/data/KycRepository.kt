package com.ludogame.wallet.data
import android.net.Uri
import javax.inject.Inject
enum class KycDocument { PAN, AADHAAR, SELFIE }
enum class KycStatus { NOT_SUBMITTED, PENDING, VERIFIED, REJECTED }
data class KycResult(val status:KycStatus,val rejectedReason:String?=null)
interface KycRepository { suspend fun upload(type:KycDocument,uri:Uri):KycResult }
class NetworkKycRepository @Inject constructor():KycRepository { override suspend fun upload(type:KycDocument,uri:Uri):KycResult { throw UnsupportedOperationException("Connect this repository to the KYC upload API") } }
