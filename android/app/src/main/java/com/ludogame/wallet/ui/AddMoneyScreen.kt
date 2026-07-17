package com.ludogame.wallet.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddMoneyScreen(vm: AddMoneyViewModel, onBack: () -> Unit) {
    val state by vm.state.collectAsStateWithLifecycle()
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Add Money") },
                navigationIcon = {
                    TextButton(onClick = onBack) {
                        Text("Back")
                    }
                }
            )
        }
    ) { padding ->
        Box(Modifier.fillMaxSize().padding(padding)) {
            when (val phase = state.phase) {
                AddMoneyPhase.Entry -> AmountEntry(
                    amount = state.amount,
                    onAmount = vm::setAmount,
                    onContinue = vm::continuePayment
                )

                AddMoneyPhase.CreatingOrder -> Progress("Creating secure payment order…")
                is AddMoneyPhase.AwaitingPayment -> Progress("Payment in progress\nOrder: ${phase.order.payment_order.order_id}")
                is AddMoneyPhase.Success -> Result(
                    success = true,
                    title = "Payment successful",
                    message = "Your wallet will refresh after capture confirmation.",
                    action = onBack
                )

                is AddMoneyPhase.Failed -> Result(
                    success = false,
                    title = "Payment failed",
                    message = phase.message,
                    action = vm::tryAgain
                )
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun AmountEntry(
    amount: String,
    onAmount: (String) -> Unit,
    onContinue: () -> Unit
) {
    Column(
        Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        Text(
            "Choose amount",
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold
        )
        FlowRow(
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            listOf("100", "200", "500", "1000", "2000").forEach { value ->
                FilterChip(
                    selected = amount == value,
                    onClick = { onAmount(value) },
                    label = { Text("₹$value") }
                )
            }
        }
        OutlinedTextField(
            value = amount,
            onValueChange = onAmount,
            label = { Text("Custom Amount") },
            prefix = { Text("₹") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(Modifier.weight(1f))
        Button(
            onClick = onContinue,
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp),
            enabled = amount.toBigDecimalOrNull() != null
        ) {
            Text("Continue")
        }
    }
}

@Composable
private fun Progress(message: String) {
    Column(
        Modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        CircularProgressIndicator()
        Spacer(Modifier.height(20.dp))
        Text(message, style = MaterialTheme.typography.titleMedium)
    }
}

@Composable
private fun Result(
    success: Boolean,
    title: String,
    message: String,
    action: () -> Unit
) {
    Column(
        Modifier
            .fillMaxSize()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(
            title,
            style = MaterialTheme.typography.headlineSmall,
            color = if (success) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error
        )
        Spacer(Modifier.height(12.dp))
        Text(message)
        Spacer(Modifier.height(24.dp))
        Button(onClick = action) {
            Text(if (success) "Done" else "Try Again")
        }
    }
}
