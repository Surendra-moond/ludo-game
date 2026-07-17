package com.ludogame.wallet.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AdminDashboardScreen(onBack: () -> Unit) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Admin Wallet") },
                navigationIcon = {
                    TextButton(onClick = onBack) {
                        Text("Back")
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(
            Modifier
                .padding(padding)
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item {
                Text(
                    "Dashboard",
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold
                )
            }
            item {
                OutlinedTextField(
                    "",
                    {},
                    Modifier.fillMaxWidth(),
                    label = { Text("Search user by email or username") }
                )
            }
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    StatCard("Users", "—", Modifier.weight(1f))
                    StatCard("Transactions", "—", Modifier.weight(1f))
                }
            }
            item {
                Text("Wallet actions", style = MaterialTheme.typography.titleLarge)
            }
            item { Action("View wallet / credit / debit") }
            item { Action("Deposits and recent transactions") }
            item { Action("Withdrawals: approve or reject") }
            item { Action("KYC: approve or reject") }
        }
    }
}

@Composable
private fun StatCard(label: String, value: String, modifier: Modifier) {
    Card(modifier) {
        Column(Modifier.padding(14.dp)) {
            Text(label)
            Text(value, style = MaterialTheme.typography.headlineSmall)
        }
    }
}

@Composable
private fun Action(label: String) {
    OutlinedButton(onClick = {}, modifier = Modifier.fillMaxWidth()) {
        Text(label)
    }
}
