package com.ludogame.wallet.ui;

import com.ludogame.wallet.data.WalletRepository;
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
public final class WalletViewModel_Factory implements Factory<WalletViewModel> {
  private final Provider<WalletRepository> repoProvider;

  private WalletViewModel_Factory(Provider<WalletRepository> repoProvider) {
    this.repoProvider = repoProvider;
  }

  @Override
  public WalletViewModel get() {
    return newInstance(repoProvider.get());
  }

  public static WalletViewModel_Factory create(Provider<WalletRepository> repoProvider) {
    return new WalletViewModel_Factory(repoProvider);
  }

  public static WalletViewModel newInstance(WalletRepository repo) {
    return new WalletViewModel(repo);
  }
}
