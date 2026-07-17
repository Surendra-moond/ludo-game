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
public final class AddMoneyViewModel_Factory implements Factory<AddMoneyViewModel> {
  private final Provider<WalletRepository> repoProvider;

  private AddMoneyViewModel_Factory(Provider<WalletRepository> repoProvider) {
    this.repoProvider = repoProvider;
  }

  @Override
  public AddMoneyViewModel get() {
    return newInstance(repoProvider.get());
  }

  public static AddMoneyViewModel_Factory create(Provider<WalletRepository> repoProvider) {
    return new AddMoneyViewModel_Factory(repoProvider);
  }

  public static AddMoneyViewModel newInstance(WalletRepository repo) {
    return new AddMoneyViewModel(repo);
  }
}
