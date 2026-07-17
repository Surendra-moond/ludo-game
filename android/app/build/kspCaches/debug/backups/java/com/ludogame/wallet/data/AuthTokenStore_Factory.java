package com.ludogame.wallet.data;

import android.content.Context;
import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

@ScopeMetadata("javax.inject.Singleton")
@QualifierMetadata("dagger.hilt.android.qualifiers.ApplicationContext")
@DaggerGenerated
@Generated(
    value = "dagger.internal.codegen.ComponentProcessor",
    comments = "https://dagger.dev"
)
@SuppressWarnings({
    "unchecked",
    "rawtypes",
    "KotlinInternal",
    "KotlinInternalInJava",
    "cast",
    "deprecation",
    "nullness:initialization.field.uninitialized"
})
public final class AuthTokenStore_Factory implements Factory<AuthTokenStore> {
  private final Provider<Context> contextProvider;

  private AuthTokenStore_Factory(Provider<Context> contextProvider) {
    this.contextProvider = contextProvider;
  }

  @Override
  public AuthTokenStore get() {
    return newInstance(contextProvider.get());
  }

  public static AuthTokenStore_Factory create(Provider<Context> contextProvider) {
    return new AuthTokenStore_Factory(contextProvider);
  }

  public static AuthTokenStore newInstance(Context context) {
    return new AuthTokenStore(context);
  }
}
