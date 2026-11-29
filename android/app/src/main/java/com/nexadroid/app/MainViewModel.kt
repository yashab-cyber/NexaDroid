package com.nexadroid.app

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.nexadroid.core.model.RoutingMode
import com.nexadroid.database.NexaPreferencesDataStore
import com.nexadroid.database.NexaUserPreferences
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class MainViewModel @Inject constructor(
    private val preferencesDataStore: NexaPreferencesDataStore
) : ViewModel() {

    val preferences: StateFlow<NexaUserPreferences> = preferencesDataStore.preferences
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), NexaUserPreferences())

    fun completeOnboarding(selectedMode: RoutingMode) {
        viewModelScope.launch {
            preferencesDataStore.setRoutingMode(selectedMode)
            if (selectedMode == RoutingMode.OFFLINE) {
                preferencesDataStore.setOfflineMode(true)
            }
            preferencesDataStore.setOnboardingCompleted(true)
        }
    }
}
