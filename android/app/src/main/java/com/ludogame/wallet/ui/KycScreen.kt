package com.ludogame.wallet.ui

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import coil3.compose.AsyncImage
import com.ludogame.wallet.data.*
import java.io.File

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun KycScreen(vm: KycViewModel, onBack: () -> Unit) {
    val state by vm.state.collectAsStateWithLifecycle()
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("KYC Verification") },
                navigationIcon = {
                    TextButton(onClick = onBack) {
                        Text("Back")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            Modifier
                .padding(padding)
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text(
                "Upload clear photos. Your documents are reviewed securely.",
                style = MaterialTheme.typography.bodyMedium
            )
            KycCard("PAN Card", KycDocument.PAN, state.pan, vm::upload)
            KycCard("Aadhaar Card", KycDocument.AADHAAR, state.aadhaar, vm::upload)
            KycCard("Selfie", KycDocument.SELFIE, state.selfie, vm::upload)
        }
    }
}

@Composable
private fun KycCard(
    title: String,
    type: KycDocument,
    item: KycItemState,
    onUpload: (KycDocument, Uri) -> Unit
) {
    val context = LocalContext.current
    var cameraUri by remember { mutableStateOf<Uri?>(null) }
    val gallery = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) {
        it?.let { uri -> onUpload(type, uri) }
    }
    val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { ok ->
        if (ok) cameraUri?.let { onUpload(type, it) }
    }

    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            item.uri?.let {
                AsyncImage(
                    model = it,
                    contentDescription = "$title preview",
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(150.dp),
                    contentScale = ContentScale.Crop
                )
            }
            when (item.result.status) {
                KycStatus.VERIFIED -> Text("Verified", color = MaterialTheme.colorScheme.primary)
                KycStatus.PENDING -> Text("Verification pending")
                KycStatus.REJECTED -> Text(
                    item.result.rejectedReason ?: "Rejected",
                    color = MaterialTheme.colorScheme.error
                )

                else -> Unit
            }
            if (item.progress) LinearProgressIndicator(Modifier.fillMaxWidth())
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { gallery.launch("image/*") }) {
                    Text(if (item.uri == null) "Gallery" else "Retry Upload")
                }
                Button(onClick = {
                    cameraUri = createImageUri(context)
                    cameraUri?.let { camera.launch(it) }
                }) {
                    Text("Camera")
                }
            }
        }
    }
}

private fun createImageUri(context: Context): Uri? = runCatching {
    val directory = File(context.cacheDir, "kyc").apply { mkdirs() }
    FileProvider.getUriForFile(
        context,
        "${context.packageName}.fileprovider",
        File(directory, "${System.currentTimeMillis()}.jpg")
    )
}.getOrNull()
