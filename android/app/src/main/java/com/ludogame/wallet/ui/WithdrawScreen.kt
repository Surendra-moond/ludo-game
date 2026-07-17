package com.ludogame.wallet.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import java.math.BigDecimal
import java.text.NumberFormat
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun WithdrawScreen(vm: WithdrawViewModel, onBack: () -> Unit) {
    val state by vm.state.collectAsStateWithLifecycle()
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Withdraw") },
                navigationIcon = {
                    TextButton(onClick = onBack) {
                        Text("Back")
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

            else -> WithdrawContent(state, vm, Modifier.padding(padding))
        }
    }
}

@Composable
private fun WithdrawContent(s: WithdrawUiState, vm: WithdrawViewModel, modifier: Modifier) {
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        item {
            Card(
                Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer)
            ) {
                Column(Modifier.padding(18.dp)) {
                    Text("Available Winning Balance")
                    Text(
                        inr(s.wallet?.winning_balance),
                        style = MaterialTheme.typography.headlineMedium,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        "Only winning balance can be withdrawn",
                        style = MaterialTheme.typography.bodySmall
                    )
                }
            }
        }
        item {
            Text(
                "Withdrawal amount",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold
            )
            OutlinedTextField(
                s.amount,
                vm::amount,
                Modifier.fillMaxWidth(),
                label = { Text("Amount") },
                prefix = { Text("₹") },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                singleLine = true
            )
            Text("Minimum withdrawal: ₹100", style = MaterialTheme.typography.bodySmall)
        }
        item {
            Text(
                "Payout details",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold
            )
            OutlinedTextField(
                s.bankDetails,
                vm::bank,
                Modifier.fillMaxWidth(),
                label = { Text("Bank details") },
                placeholder = { Text("Account number / bank reference") },
                singleLine = true
            )
            Text("or", modifier = Modifier.padding(vertical = 4.dp))
            OutlinedTextField(
                s.upiId,
                vm::upi,
                Modifier.fillMaxWidth(),
                label = { Text("UPI ID") },
                placeholder = { Text("name@bank") },
                singleLine = true
            )
        }
        if (s.error != null) {
            item {
                Text(s.error, color = MaterialTheme.colorScheme.error)
            }
        }
        item {
            Button(
                onClick = vm::submit,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(52.dp),
                enabled = !s.submitting
            ) {
                if (s.submitting) {
                    CircularProgressIndicator(Modifier.size(22.dp), strokeWidth = 2.dp)
                } else {
                    Text("Submit Withdrawal Request")
                }
            }
        }
        if (s.submitted) {
            item {
                Card(
                    Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.tertiaryContainer)
                ) {
                    Column(Modifier.padding(16.dp)) {
                        Text("Request submitted", fontWeight = FontWeight.Bold)
                        Text("Your withdrawal request is pending admin approval.")
                    }
                }
            }
        }
        item {
            Text(
                "Previous Withdrawals",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold
            )
        }
        if (s.requests.isEmpty()) {
            item {
                Text("No withdrawal requests yet.", style = MaterialTheme.typography.bodyMedium)
            }
        }
        items(s.requests, key = { it.id }) {
            WithdrawalRow(it)
        }
    }
}

@Composable
private fun WithdrawalRow(item: com.ludogame.wallet.data.WithdrawalDto) {
    ListItem(
        headlineContent = {
            Text(inr(item.amount), fontWeight = FontWeight.SemiBold)
        },
        supportingContent = {
            Text(item.reason ?: "Requested ${item.created_at}")
        },
        trailingContent = {
            AssistChip(onClick = {}, label = { Text(item.status.replaceFirstChar { it.uppercase() }) })
        }
    )
}

private fun inr(value: String?) = NumberFormat.getCurrencyInstance(Locale("en", "IN"))
    .format(value?.toBigDecimalOrNull() ?: BigDecimal.ZERO)
