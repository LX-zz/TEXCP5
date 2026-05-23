from threading import Lock
from typing import Any

from fastapi import WebSocket

from app.schemas import TaskCreate, TaskStatus


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, dict[str, Any]] = {}
        self._next_id = 1
        self._lock = Lock()

    def create(self, payload: TaskCreate, owner_id: int) -> dict[str, Any]:
        data = payload.model_dump()
        data["status"] = payload.status.value

        with self._lock:
            task_id = self._next_id
            self._next_id += 1
            task = {"id": task_id, **data, "owner_id": owner_id}
            self._tasks[task_id] = task

        return task.copy()

    def list_for_owner(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        min_priority: int | None = None,
    ) -> list[dict[str, Any]]:
        tasks = [task for task in self._tasks.values() if task["owner_id"] == owner_id]
        if status is not None:
            tasks = [task for task in tasks if task["status"] == status.value]
        if min_priority is not None:
            tasks = [task for task in tasks if task["priority"] >= min_priority]
        return [task.copy() for task in tasks]

    def get(self, task_id: int) -> dict[str, Any] | None:
        task = self._tasks.get(task_id)
        return task.copy() if task else None

    def update_status(self, task_id: int, new_status: TaskStatus) -> dict[str, Any] | None:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return None
            task["status"] = new_status.value
            return task.copy()

    def delete(self, task_id: int) -> bool:
        with self._lock:
            return self._tasks.pop(task_id, None) is not None

    def stats(self) -> dict[str, Any]:
        by_status = {status.value: 0 for status in TaskStatus}
        for task in self._tasks.values():
            by_status[task["status"]] += 1
        return {"total_tasks": len(self._tasks), "by_status": by_status}

    def clear(self) -> None:
        with self._lock:
            self._tasks.clear()
            self._next_id = 1


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[WebSocket, str]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, {})[websocket] = username
        await self.broadcast(
            room_id,
            {"type": "user_joined", "room_id": room_id, "username": username},
        )

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if room is None:
            return

        room.pop(websocket, None)
        if not room:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict[str, Any]) -> None:
        room = self.rooms.get(room_id, {})
        for websocket in list(room.keys()):
            await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(set(self.rooms.get(room_id, {}).values()))

    def clear(self) -> None:
        self.rooms.clear()


task_storage = TaskStorage()
room_manager = RoomManager()
