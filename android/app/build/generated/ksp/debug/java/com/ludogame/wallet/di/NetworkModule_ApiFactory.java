package com.ludogame.wallet.di;

import com.ludogame.wallet.data.AuthTokenStore;
import com.ludogame.wallet.data.WalletApi;
import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Preconditions;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

@ScopeMetadata("javax.inject.Singleton")
@QualifierMetadata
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
public final class NetworkModule_ApiFactory implements Factory<WalletApi> {
  private final Provider<AuthTokenStore> tokensProvider;

  private NetworkModule_ApiFactory(Provider<AuthTokenStore> tokensProvider) {
    this.tokensProvider = tokensProvider;
  }

  @Override
  public WalletApi get() {
    return api(tokensProvider.get());
  }

  public static NetworkModule_ApiFactory create(Provider<AuthTokenStore> tokensProvider) {
    return new NetworkModule_ApiFactory(tokensProvider);
  }

  public static WalletApi api(AuthTokenStore tokens) {
    return Preconditions.checkNotNullFromProvides(NetworkModule.INSTANCE.api(tokens));
  }
}
