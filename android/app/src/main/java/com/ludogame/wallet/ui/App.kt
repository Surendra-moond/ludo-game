package com.ludogame.wallet.ui

import androidx.compose.runtime.Composable
import com.ludogame.wallet.ui.navigation.LudoWalletNavGraph
import com.ludogame.wallet.ui.theme.LudoWalletTheme

@Composable
fun App() {
   LudoWalletTheme {
       LudoWalletNavGraph()
   }
}
