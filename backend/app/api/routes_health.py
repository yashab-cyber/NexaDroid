"""Health and capabilities endpoints."""

from fastapi import APIRouter, Depends

from ..config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(settings: Settings = Depends(get_settings)) -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "database_backend": "postgresql" if "postgresql" in settings.database_url else "sqlite",
        "cloud_providers_configured": {
            "openai": bool(settings.openai_api_key),
            "anthropic": bool(settings.anthropic_api_key),
            "gemini": bool(settings.gemini_api_key),
        },
        "allow_cloud_screen_analysis": settings.allow_cloud_screen_analysis,
    }
