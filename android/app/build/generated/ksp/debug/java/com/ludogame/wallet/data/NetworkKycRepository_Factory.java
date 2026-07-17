package com.ludogame.wallet.data;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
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
public final class NetworkKycRepository_Factory implements Factory<NetworkKycRepository> {
  @Override
  public NetworkKycRepository get() {
    return newInstance();
  }

  public static NetworkKycRepository_Factory create() {
    return InstanceHolder.INSTANCE;
  }

  public static NetworkKycRepository newInstance() {
    return new NetworkKycRepository();
  }

  private static final class InstanceHolder {
    static final NetworkKycRepository_Factory INSTANCE = new NetworkKycRepository_Factory();
  }
}
