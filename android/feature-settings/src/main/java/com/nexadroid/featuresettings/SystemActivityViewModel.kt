package com.nexadroid.featuresettings

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.nexadroid.automation.AutomationEngine
import com.nexadroid.core.model.AuditLogEntry
import com.nexadroid.database.MemoryDao
import com.nexadroid.database.ProjectDao
import com.nexadroid.database.ScreenSnapshotDao
import com.nexadroid.database.UsageMetricDao
import com.nexadroid.networking.ConnectivityMonitor
import com.nexadroid.networking.NexaBackendClient
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import javax.inject.Inject

data class SystemActivityUiState(
    val memoryCount: Int = 0,
    val screenCount: Int = 0,
    val projectCount: Int = 0,
    val aiRequestCount: Int = 0,
    val totalTokens: Int = 0,
    val isOnline: Boolean = true,
    val wsConnected: Boolean = false,
    val auditLogs: List<AuditLogEntry> = emptyList()
)

@HiltViewModel
class SystemActivityViewModel @Inject constructor(
    memoryDao: MemoryDao,
    screenSnapshotDao: ScreenSnapshotDao,
    projectDao: ProjectDao,
    usageMetricDao: UsageMetricDao,
    automationEngine: AutomationEngine,
    connectivityMonitor: ConnectivityMonitor,
    backendClient: NexaBackendClient
) : ViewModel() {

    val uiState: StateFlow<SystemActivityUiState> = combine(
        memoryDao.observeAll(),
        screenSnapshotDao.observeAll(),
        projectDao.observeProjects(),
        usageMetricDao.observeMetrics(),
        automationEngine.auditHistory,
        connectivityMonitor.isOnline,
        backendClient.wsConnected
    ) { arr ->
        @Suppress("UNCHECKED_CAST")
        val memories = arr[0] as List<*>
        @Suppress("UNCHECKED_CAST")
        val screens = arr[1] as List<*>
        @Suppress("UNCHECKED_CAST")
        val projects = arr[2] as List<*>
        @Suppress("UNCHECKED_CAST")
        val metrics = arr[3] as List<com.nexadroid.database.UsageMetricEntity>
        @Suppress("UNCHECKED_CAST")
        val audits = arr[4] as List<AuditLogEntry>
        val online = arr[5] as Boolean
        val ws = arr[6] as Boolean

        SystemActivityUiState(
            memoryCount = memories.size,
            screenCount = screens.size,
            projectCount = projects.size,
            aiRequestCount = metrics.size,
            totalTokens = metrics.sumOf { it.promptTokens + it.completionTokens },
            isOnline = online,
            wsConnected = ws,
            auditLogs = audits
        )
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), SystemActivityUiState())
}
