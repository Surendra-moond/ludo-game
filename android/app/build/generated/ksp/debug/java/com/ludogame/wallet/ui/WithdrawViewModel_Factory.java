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
public final class WithdrawViewModel_Factory implements Factory<WithdrawViewModel> {
  private final Provider<WalletRepository> repositoryProvider;

  private WithdrawViewModel_Factory(Provider<WalletRepository> repositoryProvider) {
    this.repositoryProvider = repositoryProvider;
  }

  @Override
  public WithdrawViewModel get() {
    return newInstance(repositoryProvider.get());
  }

  public static WithdrawViewModel_Factory create(Provider<WalletRepository> repositoryProvider) {
    return new WithdrawViewModel_Factory(repositoryProvider);
  }

  public static WithdrawViewModel newInstance(WalletRepository repository) {
    return new WithdrawViewModel(repository);
  }
}
