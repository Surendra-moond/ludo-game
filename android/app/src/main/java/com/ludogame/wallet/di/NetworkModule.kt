package com.ludogame.wallet.di
import com.ludogame.wallet.data.*
import com.squareup.moshi.Moshi
import com.squareup.moshi.kotlin.reflect.KotlinJsonAdapterFactory
import dagger.Binds
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.moshi.MoshiConverterFactory
import javax.inject.Singleton
@Module @InstallIn(SingletonComponent::class) abstract class RepositoryModule { @Binds abstract fun bindWalletRepository(value:NetworkWalletRepository):WalletRepository; @Binds abstract fun bindKycRepository(value:NetworkKycRepository):KycRepository }
@Module @InstallIn(SingletonComponent::class) object NetworkModule { @Provides @Singleton fun api(tokens:AuthTokenStore):WalletApi { val client=OkHttpClient.Builder().addInterceptor{chain->val request=chain.request().newBuilder().apply{tokens.token()?.let{header("Authorization","Bearer $it")}}.build();chain.proceed(request)}.addInterceptor(HttpLoggingInterceptor().apply{level=HttpLoggingInterceptor.Level.BASIC}).build(); return Retrofit.Builder().baseUrl("https://YOUR_API_HOST/api/v1/").client(client).addConverterFactory(MoshiConverterFactory.create(Moshi.Builder().addLast(KotlinJsonAdapterFactory()).build())).build().create(WalletApi::class.java) } }
