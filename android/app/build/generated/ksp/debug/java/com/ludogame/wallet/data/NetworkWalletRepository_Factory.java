package com.ludogame.wallet.data;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

@ScopeMetadata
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
public final class NetworkWalletRepository_Factory implements Factory<NetworkWalletRepository> {
  private final Provider<WalletApi> apiProvider;

  private NetworkWalletRepository_Factory(Provider<WalletApi> apiProvider) {
    this.apiProvider = apiProvider;
  }

  @Override
  public NetworkWalletRepository get() {
    return newInstance(apiProvider.get());
  }

  public static NetworkWalletRepository_Factory create(Provider<WalletApi> apiProvider) {
    return new NetworkWalletRepository_Factory(apiProvider);
  }

  public static NetworkWalletRepository newInstance(WalletApi api) {
    return new NetworkWalletRepository(api);
  }
}
