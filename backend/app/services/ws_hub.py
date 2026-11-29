"""Real-time WebSocket hub for streaming AI replies and system telemetry events."""

import json
from typing import Any, Dict, Set

from fastapi import WebSocket


class WebSocketHub:
    def __init__(self) -> None:
        self._connections: Set[WebSocket] = set()

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._connections.add(ws)

    def disconnect(self, ws: WebSocket) -> None:
        self._connections.discard(ws)

    async def send_event(self, ws: WebSocket, event_type: str, payload: Dict[str, Any]) -> None:
        await ws.send_text(json.dumps({"event": event_type, "data": payload}))

    async def broadcast(self, event_type: str, payload: Dict[str, Any]) -> None:
        stale = []
        message = json.dumps({"event": event_type, "data": payload})
        for ws in list(self._connections):
            try:
                await ws.send_text(message)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self._connections.discard(ws)


ws_hub = WebSocketHub()
