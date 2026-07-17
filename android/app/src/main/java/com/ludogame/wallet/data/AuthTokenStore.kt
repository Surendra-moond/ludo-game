package com.ludogame.wallet.data
import android.content.Context
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton
@Singleton class AuthTokenStore @Inject constructor(@ApplicationContext context:Context){private val prefs=context.getSharedPreferences("auth",Context.MODE_PRIVATE);fun token():String?=prefs.getString("access_token",null);fun save(value:String){prefs.edit().putString("access_token",value).apply()}}
