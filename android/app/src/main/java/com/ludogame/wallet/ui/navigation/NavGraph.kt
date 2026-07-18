package com.ludogame.wallet.ui.navigation

import android.net.Uri
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.ludogame.wallet.ui.AdminDashboardScreen
import com.ludogame.wallet.ui.AddMoneyScreen
import com.ludogame.wallet.ui.KycScreen
import com.ludogame.wallet.ui.login.OtpScreen
import com.ludogame.wallet.ui.WalletScreen
import com.ludogame.wallet.ui.WithdrawScreen
import com.ludogame.wallet.ui.login.LoginScreen
import com.ludogame.wallet.ui.splash.SplashScreen

object Routes {
    const val SPLASH = "splash"
    const val LOGIN = "login"
    const val OTP = "otp"
    const val HOME = "wallet"
    const val ADD_MONEY = "add-money"
    const val WITHDRAW = "withdraw"
    const val KYC = "kyc"
    const val ADMIN = "admin"
}

@Composable
fun LudoWalletNavGraph(
    modifier: Modifier = Modifier,
    navController: NavHostController = rememberNavController(),
    startDestination: String = Routes.SPLASH
) {
    NavHost(
        navController = navController,
        startDestination = startDestination,
        modifier = modifier
    ) {
        composable(Routes.SPLASH) {
            SplashScreen(
                onNavigateToHome = {
                    navController.navigate(Routes.HOME) {
                        popUpTo(Routes.SPLASH) { inclusive = true }
                    }
                },
                onNavigateToLogin = {
                    navController.navigate(Routes.LOGIN) {
                        popUpTo(Routes.SPLASH) { inclusive = true }
                    }
                }
            )
        }

        composable(Routes.LOGIN) {
            LoginScreen(onNavigateToOtp = { phoneNumber ->
                val encodedPhone = Uri.encode(phoneNumber)
                navController.navigate("${Routes.OTP}?phone=$encodedPhone") {
                    popUpTo(Routes.LOGIN) { inclusive = true }
                }
            })
        }

        composable(
            route = "${Routes.OTP}?phone={phone}",
            arguments = listOf(
                navArgument("phone") {
                    type = NavType.StringType
                    defaultValue = ""
                }
            )
        ) { backStackEntry ->
            val phoneNumber = backStackEntry.arguments?.getString("phone").orEmpty()
            OtpScreen(
                phoneNumber = phoneNumber,
                onNavigateToHome = {
                    navController.navigate(Routes.HOME) {
                        popUpTo(Routes.OTP) { inclusive = true }
                    }
                }
            )
        }

        composable(Routes.HOME) {
            WalletScreen(
                hiltViewModel(),
                onAddMoney = { navController.navigate(Routes.ADD_MONEY) },
                onWithdraw = { navController.navigate(Routes.WITHDRAW) }
            )
        }

        composable(Routes.ADD_MONEY) {
            AddMoneyScreen(hiltViewModel()) { navController.popBackStack() }
        }

        composable(Routes.WITHDRAW) {
            WithdrawScreen(hiltViewModel()) { navController.popBackStack() }
        }

        composable(Routes.KYC) {
            KycScreen(hiltViewModel()) { navController.popBackStack() }
        }

        composable(Routes.ADMIN) {
            AdminDashboardScreen { navController.popBackStack() }
        }
    }
}
