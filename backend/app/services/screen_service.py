"""Consent-gated Screen Intelligence service: OCR extraction, UI classification, entity extraction."""

import base64
import io
import json
import re
from typing import List, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import ScreenAnalysisRecord
from ..schemas import (
    MemoryCreate,
    ProposedAction,
    ScreenAnalyzeRequest,
    ScreenAnalyzeResponse,
)
from .memory_service import create_memory

_URL_RE = re.compile(r"https?://[^\s<>\"']+")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_DATE_RE = re.compile(r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})\b", re.IGNORECASE)
_AMOUNT_RE = re.compile(r"(?:\$|€|£|USD|INR)\s?\d[\d,]*(?:\.\d{2})?")


def _extract_ocr_from_base64(image_b64: str) -> str:
    try:
        from PIL import Image
        import pytesseract

        raw = base64.b64decode(image_b64, validate=True)
        img = Image.open(io.BytesIO(raw))
        return pytesseract.image_to_string(img).strip()
    except Exception:
        return ""


def _classify_screen(package_name: str, text: str) -> str:
    pkg = package_name.lower()
    lower = text.lower()
    if any(k in pkg for k in ("chrome", "browser", "firefox", "webview")) or "http" in lower:
        return "webpage"
    if any(k in pkg for k in ("whatsapp", "messaging", "slack", "telegram", "gmail", "mail")):
        return "messages"
    if any(k in pkg for k in ("docs", "pdf", "reader", "word", "notion")):
        return "document"
    if "settings" in pkg or ("wi-fi" in lower and "bluetooth" in lower):
        return "settings"
    if len(text.split()) > 60:
        return "article"
    return "app_screen"


def _summarize_and_extract(
    text: str,
    ui_texts: List[str],
    app_label: str,
    screen_type: str,
) -> Tuple[str, List[str], List[ProposedAction]]:
    combined = "\n".join(part for part in [text.strip(), " | ".join(ui_texts[:20])] if part).strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", combined) if len(s.strip()) > 12]
    if sentences:
        summary = f"[{app_label} • {screen_type}] " + " ".join(sentences[:3])[:420]
    else:
        summary = f"[{app_label} • {screen_type}] {combined[:280] or 'No readable text detected.'}"

    important: List[str] = []
    actions: List[ProposedAction] = []

    urls = list(dict.fromkeys(_URL_RE.findall(combined)))[:3]
    for url in urls:
        important.append(f"URL: {url}")
        actions.append(
            ProposedAction(
                action_type="launch_website",
                label=f"Open detected link",
                target=url,
                params={"url": url},
                risk_level="low",
                requires_confirmation=True,
            )
        )

    for email in list(dict.fromkeys(_EMAIL_RE.findall(combined)))[:3]:
        important.append(f"Contact Email: {email}")
    for date_str in list(dict.fromkeys(_DATE_RE.findall(combined)))[:3]:
        important.append(f"Date: {date_str}")
        actions.append(
            ProposedAction(
                action_type="create_reminder",
                label=f"Remind for {date_str}",
                target=f"{app_label} on {date_str}",
                params={"title": f"Follow up: {app_label} ({date_str})"},
                risk_level="low",
                requires_confirmation=True,
            )
        )
    for amt in list(dict.fromkeys(_AMOUNT_RE.findall(combined)))[:3]:
        important.append(f"Amount: {amt}")

    if not important and sentences:
        important = [s[:120] for s in sentences[:3]]

    actions.append(
        ProposedAction(
            action_type="copy_text",
            label="Copy screen summary to clipboard",
            target="clipboard",
            params={"text": summary},
            risk_level="low",
            requires_confirmation=True,
        )
    )
    return summary, important[:8], actions[:5]


async def analyze_screen(
    db: AsyncSession,
    payload: ScreenAnalyzeRequest,
) -> ScreenAnalyzeResponse:
    if not payload.consent_granted:
        raise PermissionError("Explicit user consent (consent_granted=true) is required before analyzing screen data.")

    ocr_text = payload.extracted_text.strip()
    if payload.image_base64 and not ocr_text:
        ocr_text = _extract_ocr_from_base64(payload.image_base64)

    ui_texts = [
        el.text.strip() or el.content_description.strip()
        for el in payload.ui_elements
        if (el.text.strip() or el.content_description.strip())
    ]
    merged_text = ocr_text or "\n".join(ui_texts)
    screen_type = _classify_screen(payload.app_package, merged_text)
    summary, important_items, actions = _summarize_and_extract(
        merged_text, ui_texts, payload.app_label, screen_type
    )

    saved_memory_id = None
    if payload.save_to_memory and merged_text:
        mem = await create_memory(
            db,
            MemoryCreate(
                layer="long_term",
                category="screen_capture",
                title=payload.memory_title or f"Screen Capture: {payload.app_label}",
                content=f"{summary}\n\nExtracted Text:\n{merged_text[:2500]}",
                summary=summary,
                source_type="screen_intelligence",
                importance=0.75,
                consent_verified=True,
                tags=["screen", screen_type, payload.app_package],
            ),
        )
        saved_memory_id = mem.id

    record = ScreenAnalysisRecord(
        app_package=payload.app_package,
        app_label=payload.app_label,
        screen_type=screen_type,
        extracted_text=merged_text,
        ui_elements_json=json.dumps([e.model_dump() for e in payload.ui_elements]),
        summary=summary,
        important_items_json=json.dumps(important_items),
        saved_memory_id=saved_memory_id,
        consent_verified=True,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    return ScreenAnalyzeResponse(
        id=record.id,
        app_package=record.app_package,
        app_label=record.app_label,
        screen_type=record.screen_type,
        extracted_text=record.extracted_text,
        summary=record.summary,
        important_items=important_items,
        suggested_actions=actions,
        saved_memory_id=saved_memory_id,
        created_at=record.created_at,
    )
