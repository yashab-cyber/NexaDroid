package com.nexadroid.database

import android.content.Context
import androidx.room.Room
import com.nexadroid.security.SecureCredentialStore
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideNexaDatabase(@ApplicationContext context: Context): NexaDatabase =
        Room.databaseBuilder(context, NexaDatabase::class.java, "nexadroid.db")
            .fallbackToDestructiveMigration()
            .build()

    @Provides
    fun provideMemoryDao(db: NexaDatabase): MemoryDao = db.memoryDao()

    @Provides
    fun provideKnowledgeGraphDao(db: NexaDatabase): KnowledgeGraphDao = db.knowledgeGraphDao()

    @Provides
    fun provideChatDao(db: NexaDatabase): ChatDao = db.chatDao()

    @Provides
    fun provideScreenSnapshotDao(db: NexaDatabase): ScreenSnapshotDao = db.screenSnapshotDao()

    @Provides
    fun provideProjectDao(db: NexaDatabase): ProjectDao = db.projectDao()

    @Provides
    fun provideAuditDao(db: NexaDatabase): AuditDao = db.auditDao()

    @Provides
    fun provideUsageMetricDao(db: NexaDatabase): UsageMetricDao = db.usageMetricDao()

    @Provides
    fun provideModelRegistryDao(db: NexaDatabase): ModelRegistryDao = db.modelRegistryDao()
}

@Singleton
class LocalDataWiper @Inject constructor(
    @ApplicationContext private val context: Context,
    private val database: NexaDatabase,
    private val preferencesDataStore: NexaPreferencesDataStore,
    private val credentialStore: SecureCredentialStore
) {
    suspend fun wipeAllLocalData() {
        database.memoryDao().clearAll()
        database.knowledgeGraphDao().clearEdges()
        database.knowledgeGraphDao().clearNodes()
        database.chatDao().clearAll()
        database.screenSnapshotDao().clearAll()
        database.projectDao().clearTasks()
        database.projectDao().clearProjects()
        database.auditDao().clearAll()
        database.usageMetricDao().clearAll()

        credentialStore.clearAll()
        preferencesDataStore.clearAll()

        File(context.filesDir, "models").deleteRecursively()
        File(context.cacheDir, "screen_captures").deleteRecursively()
    }
}
