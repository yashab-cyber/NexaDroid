package com.nexadroid.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.AutoAwesome
import androidx.compose.material.icons.outlined.Bolt
import androidx.compose.material.icons.outlined.Checklist
import androidx.compose.material.icons.outlined.Dashboard
import androidx.compose.material.icons.outlined.Memory
import androidx.compose.material.icons.outlined.Psychology
import androidx.compose.material.icons.outlined.ScreenshotMonitor
import androidx.compose.material.icons.outlined.Settings
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationRail
import androidx.compose.material3.NavigationRailItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.ScrollableTabRow
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.nexadroid.app.ui.automation.AutomationCenterScreen
import com.nexadroid.app.ui.chat.HomeChatScreen
import com.nexadroid.app.ui.memory.MemoryCenterScreen
import com.nexadroid.app.ui.onboarding.OnboardingScreen
import com.nexadroid.app.ui.screenintel.ScreenIntelligenceScreen
import com.nexadroid.featuresettings.ModelManagerScreen
import com.nexadroid.featuresettings.ProjectManagerScreen
import com.nexadroid.featuresettings.SettingsPrivacyScreen
import com.nexadroid.featuresettings.SystemActivityScreen
import com.nexadroid.uicomponents.NexaDroidLogo
import com.nexadroid.uicomponents.NexaDroidTheme
import dagger.hilt.android.AndroidEntryPoint

enum class NexaDestination(
    val label: String,
    val icon: ImageVector,
    val primaryGroup: Boolean
) {
    CHAT("Chat", Icons.Outlined.AutoAwesome, true),
    MEMORY("Memory", Icons.Outlined.Psychology, true),
    SCREEN("Screen", Icons.Outlined.ScreenshotMonitor, true),
    AUTOMATION("Automate", Icons.Outlined.Bolt, true),
    MODELS("Models", Icons.Outlined.Memory, false),
    PROJECTS("Projects", Icons.Outlined.Checklist, false),
    SETTINGS("Privacy", Icons.Outlined.Settings, false),
    ACTIVITY("Activity", Icons.Outlined.Dashboard, false)
}

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            val mainVm: MainViewModel = hiltViewModel()
            val prefs by mainVm.preferences.collectAsStateWithLifecycle()

            NexaDroidTheme(themeMode = prefs.themeMode) {
                if (!prefs.onboardingCompleted) {
                    Scaffold { padding ->
                        Box(Modifier.fillMaxSize().padding(padding)) {
                            OnboardingScreen(onFinish = mainVm::completeOnboarding)
                        }
                    }
                } else {
                    NexaDroidShell()
                }
            }
        }
    }
}

@Composable
private fun NexaDroidShell() {
    var current by rememberSaveable { mutableStateOf(NexaDestination.CHAT) }
    val hubDestinations = NexaDestination.entries.filter { !it.primaryGroup }

    BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
        val isWide = maxWidth >= 680.dp

        if (isWide) {
            Scaffold { padding ->
                Row(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                ) {
                    NavigationRail(
                        header = { NexaDroidLogo(size = 36.dp, modifier = Modifier.padding(top = 8.dp)) }
                    ) {
                        NexaDestination.entries.forEach { dest ->
                            NavigationRailItem(
                                selected = current == dest,
                                onClick = { current = dest },
                                icon = { Icon(dest.icon, contentDescription = dest.label) },
                                label = { Text(dest.label) }
                            )
                        }
                    }
                    Box(modifier = Modifier.weight(1f)) {
                        DestinationContent(
                            current = current,
                            onNavigate = { current = it }
                        )
                    }
                }
            }
        } else {
            Scaffold(
                bottomBar = {
                    NavigationBar {
                        NexaDestination.entries.filter { it.primaryGroup }.forEach { dest ->
                            NavigationBarItem(
                                selected = current == dest,
                                onClick = { current = dest },
                                icon = { Icon(dest.icon, contentDescription = dest.label) },
                                label = { Text(dest.label) }
                            )
                        }
                        val inHub = current in hubDestinations
                        NavigationBarItem(
                            selected = inHub,
                            onClick = {
                                if (!inHub) current = NexaDestination.MODELS
                            },
                            icon = { Icon(Icons.Outlined.Dashboard, contentDescription = "Suite") },
                            label = { Text("Suite") }
                        )
                    }
                }
            ) { padding ->
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                ) {
                    if (current in hubDestinations) {
                        val selectedIdx = hubDestinations.indexOf(current).coerceAtLeast(0)
                        ScrollableTabRow(
                            selectedTabIndex = selectedIdx,
                            edgePadding = 12.dp,
                            containerColor = MaterialTheme.colorScheme.surface
                        ) {
                            hubDestinations.forEachIndexed { idx, dest ->
                                Tab(
                                    selected = idx == selectedIdx,
                                    onClick = { current = dest },
                                    text = { Text(dest.label) },
                                    icon = { Icon(dest.icon, contentDescription = null) }
                                )
                            }
                        }
                    }
                    Box(modifier = Modifier.weight(1f)) {
                        DestinationContent(
                            current = current,
                            onNavigate = { current = it }
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun DestinationContent(
    current: NexaDestination,
    onNavigate: (NexaDestination) -> Unit
) {
    when (current) {
        NexaDestination.CHAT -> HomeChatScreen(onOpenScreenIntel = { onNavigate(NexaDestination.SCREEN) })
        NexaDestination.MEMORY -> MemoryCenterScreen()
        NexaDestination.SCREEN -> ScreenIntelligenceScreen()
        NexaDestination.AUTOMATION -> AutomationCenterScreen()
        NexaDestination.MODELS -> ModelManagerScreen()
        NexaDestination.PROJECTS -> ProjectManagerScreen()
        NexaDestination.SETTINGS -> SettingsPrivacyScreen()
        NexaDestination.ACTIVITY -> SystemActivityScreen()
    }
}
