package com.ludogame.wallet.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.ui.graphics.Color

private val DarkColorScheme = darkColorScheme(
    primary = PremiumAccent,
    secondary = PremiumAccentVariant,
    surface = PremiumSurface,
    surfaceVariant = PremiumSurfaceVariant,
    background = PremiumGradientStart,
    onBackground = PremiumOnSurface,
    onSurface = PremiumOnSurface,
    onPrimary = Color.White,
    error = PremiumError,
    onError = Color.White
)

private val LightColorScheme = lightColorScheme(
    primary = PremiumAccent,
    secondary = PremiumAccentVariant,
    surface = Color.White,
    surfaceVariant = PremiumSurfaceVariant,
    background = PremiumGradientStart,
    onBackground = PremiumOnSurface,
    onSurface = PremiumSurface,
    onPrimary = Color.White,
    error = PremiumError,
    onError = Color.White
)

@Composable
fun LudoWalletTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography(),
        shapes = Shapes(),
        content = content
    )
}
