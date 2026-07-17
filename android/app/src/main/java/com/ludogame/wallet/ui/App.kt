package com.ludogame.wallet.ui
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.navigation.compose.*
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.padding
import androidx.compose.ui.unit.dp
@Composable fun App(){ MaterialTheme(colorScheme=darkColorScheme(primary=androidx.compose.ui.graphics.Color(0xFF9CCBFF),secondary=androidx.compose.ui.graphics.Color(0xFFB7C5FF),surface=androidx.compose.ui.graphics.Color(0xFF101418))){val nav=rememberNavController();NavHost(nav,"splash"){
    composable("splash"){ com.ludogame.wallet.ui.splash.SplashScreen(onNavigateToHome={nav.navigate("wallet"){popUpTo("splash"){inclusive=true}}},onNavigateToLogin={nav.navigate("login"){popUpTo("splash"){inclusive=true}}}) }
    composable("login"){ Placeholder("Login Screen (Not Generated)") }
    composable("wallet") {
        WalletScreen(
            hiltViewModel(),
            onAddMoney = { nav.navigate("add-money") },
            onWithdraw = { nav.navigate("withdraw") }
        )
    }
    composable("add-money"){AddMoneyScreen(hiltViewModel()){nav.popBackStack()}}
    composable("withdraw"){WithdrawScreen(hiltViewModel()){nav.popBackStack()}}
    composable("kyc"){KycScreen(hiltViewModel()){nav.popBackStack()}}
    composable("admin"){AdminDashboardScreen{nav.popBackStack()}}
}}}
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun Placeholder(title:String){Scaffold(topBar={TopAppBar(title={Text(title)})}){padding->Text("Connect this destination to the payment or withdrawal flow.",modifier=Modifier.padding(padding).padding(24.dp))}}
