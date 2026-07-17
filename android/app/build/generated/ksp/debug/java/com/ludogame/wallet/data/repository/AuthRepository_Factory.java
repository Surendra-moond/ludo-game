package com.ludogame.wallet.data.repository;

import com.ludogame.wallet.data.local.AuthPreferences;
import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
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
public final class AuthRepository_Factory implements Factory<AuthRepository> {
  private final Provider<AuthPreferences> authPreferencesProvider;

  private AuthRepository_Factory(Provider<AuthPreferences> authPreferencesProvider) {
    this.authPreferencesProvider = authPreferencesProvider;
  }

  @Override
  public AuthRepository get() {
    return newInstance(authPreferencesProvider.get());
  }

  public static AuthRepository_Factory create(Provider<AuthPreferences> authPreferencesProvider) {
    return new AuthRepository_Factory(authPreferencesProvider);
  }

  public static AuthRepository newInstance(AuthPreferences authPreferences) {
    return new AuthRepository(authPreferences);
  }
}
