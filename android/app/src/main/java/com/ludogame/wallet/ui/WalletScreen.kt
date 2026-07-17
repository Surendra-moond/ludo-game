package com.ludogame.wallet.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.material3.pulltorefresh.PullToRefreshBox
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ludogame.wallet.data.TransactionDto
import com.ludogame.wallet.data.WalletDto
import java.math.BigDecimal
import java.text.NumberFormat
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun WalletScreen(
    vm: WalletViewModel,
    onAddMoney: () -> Unit,
    onWithdraw: () -> Unit
) {
    val state by vm.state.collectAsStateWithLifecycle()
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Wallet") },
                actions = {
                    IconButton(onClick = vm::refresh) {
                        Icon(Icons.Default.Refresh, "Refresh")
                    }
                }
            )
        }
    ) { padding ->
        when {
            state.loading -> Box(
                Modifier
                    .fillMaxSize()
                    .padding(padding),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator()
            }

            state.error != null && state.wallet == null -> ErrorView(
                state.error!!,
                vm::refresh,
                Modifier.padding(padding)
            )

            else -> PullToRefreshBox(
                isRefreshing = state.refreshing,
                onRefresh = vm::refresh,
                modifier = Modifier.padding(padding)
            ) {
                WalletContent(
                    state.wallet!!,
                    state.history,
                    state.error,
                    onAddMoney,
                    onWithdraw
                )
            }
        }
    }
}

@Composable
private fun WalletContent(
    wallet: WalletDto,
    history: List<TransactionDto>,
    error: String?,
    add: () -> Unit,
    withdraw: () -> Unit
) = LazyColumn(
    Modifier.fillMaxSize(),
    contentPadding = PaddingValues(16.dp),
    verticalArrangement = Arrangement.spacedBy(14.dp)
) {
    item { BalanceCard(wallet) }
    item {
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Button(onClick = add, modifier = Modifier.weight(1f)) {
                Icon(Icons.Default.Add, null)
                Spacer(Modifier.width(8.dp))
                Text("Add Money")
            }
            OutlinedButton(onClick = withdraw, modifier = Modifier.weight(1f)) {
                Icon(Icons.AutoMirrored.Filled.Send, null)
                Spacer(Modifier.width(8.dp))
                Text("Withdraw")
            }
        }
    }
    if (error != null) {
        item {
            Text(error, color = MaterialTheme.colorScheme.error)
        }
    }
    item {
        Text(
            "Transaction History",
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold
        )
    }
    items(history, key = { it.transaction_id }) {
        TransactionRow(it)
    }
}

@Composable
private fun BalanceCard(w: WalletDto) {
    Card(
        Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)
    ) {
        Column(Modifier.padding(20.dp)) {
            Text("Current Balance")
            Text(
                money(w.current_balance),
                style = MaterialTheme.typography.displaySmall,
                fontWeight = FontWeight.Bold
            )
            Spacer(Modifier.height(16.dp))
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Column {
                    Text("Winning")
                    Text(money(w.winning_balance), fontWeight = FontWeight.SemiBold)
                }
                Column {
                    Text("Bonus")
                    Text(money(w.bonus_balance), fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}

@Composable
private fun TransactionRow(t: TransactionDto) {
    ListItem(
        headlineContent = {
            Text(t.type.replace('_', ' ').replaceFirstChar { it.uppercase() })
        },
        supportingContent = {
            Text(t.description.ifBlank { t.status })
        },
        trailingContent = {
            Text(money(t.amount), fontWeight = FontWeight.Bold)
        }
    )
}

@Composable
private fun ErrorView(
    message: String,
    retry: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(message, color = MaterialTheme.colorScheme.error)
        Spacer(Modifier.height(12.dp))
        Button(retry) {
            Text("Try again")
        }
    }
}

private fun money(value: String) = NumberFormat.getCurrencyInstance(Locale("en", "IN"))
    .format(value.toBigDecimalOrNull() ?: BigDecimal.ZERO)
