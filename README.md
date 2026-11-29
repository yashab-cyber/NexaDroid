# NexaDroid — Next-Generation Android AI Operating Companion

NexaDroid is a modular, privacy-first Android AI assistant built with **Kotlin, Jetpack Compose, Material 3, MVVM, Hilt, Room, DataStore**, and a companion **Python FastAPI + WebSocket + PostgreSQL/SQLite** backend.

## Core Capabilities

- **Hybrid AI Routing (`:ai-engine`, `:local-models`, `:cloud-ai`)**: Routes queries between on-device offline models (`NexaCore` built-in RAG engine + Ollama/llama.cpp GGUF models) and authorized cloud providers (OpenAI, Anthropic, Gemini, or Backend Proxy) with automatic offline fallback and token telemetry.
- **Multi-Layer Personal Memory & Knowledge Graph (`:memory`, `:database`)**: Short-term session context, long-term approved memories, dense 128-dim semantic vector search + lexical hybrid ranking, automatic entity/relation Knowledge Graph visualization, and JSON/Markdown export.
- **Consent-Gated Screen Intelligence (`:screen-intelligence`)**: On-demand `MediaProjection` foreground screenshot capture, ML Kit on-device OCR, Accessibility UI tree reader (never reading password fields or excluded apps), entity extraction, and selective memory saving.
- **Confirmation-Gated Android Automation (`:automation`)**: Open apps, navigate Android settings, schedule WorkManager reminders, launch URLs, copy/share text, open SMS drafts, manage active notifications, and run multi-step workflows with auditable execution history.
- **Voice Intelligence (`:voice`)**: Speech-to-Text, configurable Text-to-Speech, conversation interruption (barge-in), and opt-in foreground wake-phrase handling.
- **Security & Privacy (`:security`)**: Keystore AES-256-GCM encryption, `EncryptedSharedPreferences` for API keys, live Permission Dashboard, excluded app protections, and total local data wipe.

## Project Layout

```text
.
├── android/                   # 14-module Android Studio Gradle project
│   ├── app/                   # Entry point, Navigation, Onboarding, Chat, Memory, Screen, Automation
│   ├── core/                  # Domain models, Dispatchers, TextUtils
│   ├── security/              # CryptoManager, SecureCredentialStore, PrivacyPolicyGuard, PermissionAuditor
│   ├── database/              # Room NexaDatabase (10 entities), DataStore, LocalDataWiper
│   ├── networking/            # OkHttp, ConnectivityMonitor, CloudApiClients, NexaBackendClient
│   ├── local-models/          # LocalModelRegistry, ModelDownloadManager, LocalInferenceEngine
│   ├── cloud-ai/              # CloudAiOrchestrator
│   ├── ai-engine/             # HybridAiRouter, IntentActionParser
│   ├── memory/                # EmbeddingEngine, KnowledgeGraphEngine, MemoryRepository
│   ├── screen-intelligence/   # ScreenCaptureService, NexaAccessibilityService, ScreenIntelligenceEngine
│   ├── automation/            # AutomationEngine, ReminderWorker, NexaNotificationListenerService
│   ├── voice/                 # SpeechToTextManager, TextToSpeechManager, VoiceConversationController
│   ├── ui-components/         # NexaDroidTheme, NexaDroidLogo, NeuralPulseOrb, KnowledgeGraphCanvas
│   └── feature-settings/      # AI Model Manager, Project & Task Manager, Settings & Privacy, Activity Dashboard
├── backend/                   # Python FastAPI REST + WebSocket backend + pytest suite
├── config/                    # .env.example configuration template
├── docs/                      # Architecture, API, Security, and Build documentation
└── docker-compose.yml         # FastAPI + PostgreSQL 16 deployment stack
```

## Quick Start

See [BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md), [ARCHITECTURE.md](docs/ARCHITECTURE.md), [API.md](docs/API.md), and [SECURITY_PRIVACY.md](docs/SECURITY_PRIVACY.md).
