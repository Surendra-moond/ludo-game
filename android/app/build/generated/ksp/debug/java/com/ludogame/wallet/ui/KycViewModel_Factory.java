package com.ludogame.wallet.ui;

import com.ludogame.wallet.data.KycRepository;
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
public final class KycViewModel_Factory implements Factory<KycViewModel> {
  private final Provider<KycRepository> repositoryProvider;

  private KycViewModel_Factory(Provider<KycRepository> repositoryProvider) {
    this.repositoryProvider = repositoryProvider;
  }

  @Override
  public KycViewModel get() {
    return newInstance(repositoryProvider.get());
  }

  public static KycViewModel_Factory create(Provider<KycRepository> repositoryProvider) {
    return new KycViewModel_Factory(repositoryProvider);
  }

  public static KycViewModel newInstance(KycRepository repository) {
    return new KycViewModel(repository);
  }
}
