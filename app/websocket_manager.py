from typing import Dict, List
from fastapi import WebSocket

class RoomManager:
    def __init__(self):
        self._rooms: Dict[str, Dict[str, WebSocket]] = {}
    
    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self._rooms:
            self._rooms[room_id] = {}
        self._rooms[room_id][username] = websocket
        await self.broadcast(room_id, {"type": "system", "message": f"{username} joined the room"})
    
    def disconnect(self, room_id: str, username: str):
        if room_id in self._rooms and username in self._rooms[room_id]:
            del self._rooms[room_id][username]
            if not self._rooms[room_id]:
                del self._rooms[room_id]
    
    async def broadcast(self, room_id: str, payload: dict):
        if room_id not in self._rooms:
            return
        disconnected = []
        for username, ws in self._rooms[room_id].items():
            try:
                await ws.send_json(payload)
            except:
                disconnected.append(username)
        for username in disconnected:
            self.disconnect(room_id, username)
    
    def get_users(self, room_id: str) -> List[str]:
        if room_id not in self._rooms:
            return []
        return list(self._rooms[room_id].keys())

room_manager = RoomManager()
