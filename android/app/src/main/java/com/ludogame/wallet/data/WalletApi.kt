package com.ludogame.wallet.data
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Query
data class WalletDto(val current_balance:String,val winning_balance:String,val bonus_balance:String,val recent_transactions:List<TransactionDto>)
data class TransactionDto(val transaction_id:String,val type:String,val amount:String,val status:String,val description:String,val created_at:String)
data class HistoryDto(val items:List<TransactionDto>,val total:Int,val page:Int,val page_size:Int)
data class DepositOrderRequest(val amount:String)
data class PaymentOrderDto(val order_id:String,val provider:String,val amount:String,val currency:String,val status:String)
data class DepositOrderDto(val transaction:TransactionDto,val payment_order:PaymentOrderDto)
data class WithdrawalRequestDto(val amount:String)
data class WithdrawalDto(val id:String,val user_id:String,val amount:String,val status:String,val reason:String?,val created_at:String,val updated_at:String)
data class WithdrawalPageDto(val items:List<WithdrawalDto>,val total:Int,val page:Int,val page_size:Int)
data class SendOtpRequest(val phone_number:String)
data class VerifyOtpRequest(val phone_number:String,val code:String)
data class RefreshTokenRequest(val refresh_token:String)
data class AuthResponse(val access_token:String,val refresh_token:String,val token_type:String)
interface WalletApi {
    @GET("wallet")
    suspend fun wallet():WalletDto

    @GET("wallet/history")
    suspend fun history(
        @Query("page") page:Int = 1,
        @Query("page_size") size:Int = 20
    ):HistoryDto

    @POST("wallet/deposits/orders")
    suspend fun createDepositOrder(@Body request:DepositOrderRequest):DepositOrderDto

    @GET("wallet/withdrawals")
    suspend fun withdrawals():WithdrawalPageDto

    @POST("wallet/withdrawals")
    suspend fun createWithdrawal(@Body request:WithdrawalRequestDto):WithdrawalDto

    @POST("auth/send-otp")
    suspend fun sendOtp(@Body request:SendOtpRequest)

    @POST("auth/verify-otp")
    suspend fun verifyOtp(@Body request:VerifyOtpRequest):AuthResponse

    @POST("auth/refresh")
    suspend fun refreshToken(@Body request:RefreshTokenRequest):AuthResponse
}
