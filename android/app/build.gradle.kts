plugins { id("com.android.application"); id("org.jetbrains.kotlin.android"); id("org.jetbrains.kotlin.plugin.compose"); id("com.google.dagger.hilt.android"); id("com.google.devtools.ksp") }
android { namespace="com.ludogame.wallet"; compileSdk=36
 defaultConfig { applicationId="com.ludogame.wallet"; minSdk=26; targetSdk=36; versionCode=1; versionName="1.0" }
 buildFeatures { compose=true; buildConfig=true }
 compileOptions { sourceCompatibility = JavaVersion.VERSION_21; targetCompatibility = JavaVersion.VERSION_21 }
 kotlin {
  compilerOptions {
   jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_21)
  }
 }
}
dependencies {
 implementation(platform("androidx.compose:compose-bom:2026.06.00")); implementation("androidx.activity:activity-compose:1.13.0"); implementation("androidx.core:core-ktx:1.17.0"); implementation("androidx.compose.material3:material3"); implementation("androidx.compose.material:material-icons-extended"); implementation("androidx.compose.ui:ui-tooling-preview"); debugImplementation("androidx.compose.ui:ui-tooling")
 implementation("androidx.lifecycle:lifecycle-runtime-compose:2.10.0"); implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.10.0"); implementation("androidx.navigation:navigation-compose:2.9.6"); implementation("androidx.hilt:hilt-navigation-compose:1.3.0")
 implementation("com.google.dagger:hilt-android:2.57.2"); ksp("com.google.dagger:hilt-compiler:2.57.2")
 implementation("com.squareup.retrofit2:retrofit:2.11.0"); implementation("com.squareup.retrofit2:converter-moshi:2.11.0"); implementation("com.squareup.moshi:moshi-kotlin:1.15.2"); implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")
 implementation("io.coil-kt.coil3:coil-compose:3.3.0")
 implementation("androidx.datastore:datastore-preferences:1.1.1")
}
