package com.nexadroid.localmodels

import com.nexadroid.core.model.ActionRiskLevel
import com.nexadroid.core.model.ActionType
import com.nexadroid.core.model.MemoryItem
import com.nexadroid.core.model.MemoryLayer
import com.nexadroid.core.model.MemorySearchHit
import com.nexadroid.core.model.ProposedAction
import com.nexadroid.networking.CloudApiClients
import kotlinx.serialization.json.Json
import okhttp3.OkHttpClient
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class LocalInferenceEngineTest {
    @Test
    fun offlineEngineSynthesizesMemoriesAndActions() {
        val dummyClients = CloudApiClients(
            httpClient = OkHttpClient(),
            dispatchers = com.nexadroid.core.common.DefaultDispatcherProvider(),
            json = Json { ignoreUnknownKeys = true }
        )
        val engine = LocalInferenceEngine(dummyClients)
        val mem = MemoryItem(
            id = "m1",
            layer = MemoryLayer.LONG_TERM,
            category = "project",
            title = "Project Atlas",
            content = "Deploy on Friday",
            summary = "Deploy on Friday"
        )
        val action = ProposedAction(
            id = "a1",
            actionType = ActionType.CREATE_REMINDER,
            label = "Create Reminder",
            target = "Deploy Atlas",
            riskLevel = ActionRiskLevel.LOW
        )

        val reply = engine.runNexaCoreOffline(
            userMessage = "What about Project Atlas?",
            retrievedMemories = listOf(MemorySearchHit(mem, 0.92f, listOf("Project Atlas -> Friday"))),
            proposedActions = listOf(action)
        )
        assertEquals("nexa-core-offline", reply.modelUsed)
        assertTrue(reply.content.contains("Project Atlas"))
        assertTrue(reply.content.contains("Create Reminder"))
    }
}
