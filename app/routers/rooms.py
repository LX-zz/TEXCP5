from typing import Any

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from app.schemas import RoomUsers
from app.storage import room_manager


router = APIRouter(tags=["rooms"])


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str | None = Query(default=None),
) -> None:
    if username is None or not username.strip():
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)

    try:
        while True:
            payload: dict[str, Any] = await websocket.receive_json()
            if payload.get("type") != "message":
                await websocket.send_json(
                    {"type": "error", "detail": "Unsupported message type"}
                )
                continue

            text = str(payload.get("text", ""))
            if len(text) > 300:
                await websocket.send_json(
                    {"type": "error", "detail": "Message is too long"}
                )
                continue

            await room_manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
async def get_room_users(room_id: str) -> RoomUsers:
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))
