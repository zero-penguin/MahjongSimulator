from fastapi import WebSocket
from collections import defaultdict
import asyncio

class ConnectionManager:
    def __init__(self):
        # room_id -> WebSocket list
        self.active_connections: dict[str, list[WebSocket]] = defaultdict(list)

        # room_id -> player_name list
        self.player_names: dict[str, list[str]] = defaultdict(list)

        # room_id -> {player_name: ai_mode}
        self.player_ai_modes: dict[str, dict[str, bool]] = defaultdict(dict)

        # room_id -> asyncio.Lock（同時接続の競合防止用）
        self.locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    # -----------------------------
    # WebSocket 接続
    # -----------------------------
    async def connect(self, websocket: WebSocket, room_id: str, player_name: str, ai_mode: bool = False):
        await websocket.accept()
        self.active_connections[room_id].append(websocket)
        self.player_names[room_id].append(player_name)
        self.player_ai_modes[room_id][player_name] = ai_mode
        print(f"[{room_id}] {player_name} が接続 (AI: {ai_mode})")

    # -----------------------------
    # WebSocket 切断
    # -----------------------------
    async def disconnect(self, websocket: WebSocket, room_id: str, player_name: str):
        if websocket in self.active_connections.get(room_id, []):
            self.active_connections[room_id].remove(websocket)
        if player_name in self.player_names.get(room_id, []):
            self.player_names[room_id].remove(player_name)
        if player_name in self.player_ai_modes.get(room_id, {}):
            del self.player_ai_modes[room_id][player_name]
        print(f"[{room_id}] {player_name} が切断")

    # -----------------------------
    # 単一WebSocketにデータ送信
    # -----------------------------
    async def send_json(self, websocket: WebSocket, data: dict):
        try:
            await websocket.send_json(data)
        except Exception as e:
            print(f"送信エラー: {e}")

    # -----------------------------
    # room_id内全員にブロードキャスト
    # -----------------------------
    async def broadcast(self, room_id: str, data: dict):
        async with self.locks[room_id]:
            to_remove = []
            for ws in self.active_connections.get(room_id, []):
                try:
                    await ws.send_json(data)
                except Exception as e:
                    print(f"[{room_id}] broadcastエラー: {e}")
                    to_remove.append(ws)
            # 送信失敗したWebSocketを削除
            for ws in to_remove:
                self.active_connections[room_id].remove(ws)

    # -----------------------------
    # room_idの接続人数
    # -----------------------------
    async def count(self, room_id: str) -> int:
        async with self.locks[room_id]:
            return len(self.active_connections.get(room_id, []))

    # -----------------------------
    # room_idのプレイヤー名リスト取得
    # -----------------------------
    async def get_player_names(self, room_id: str) -> list[str]:
        async with self.locks[room_id]:
            return list(self.player_names.get(room_id, []))

    # -----------------------------
    # ゲーム開始時に全プレイヤーの名前と ai_mode を返すための関数
    # -----------------------------
    def get_players_info(self, room_id: str):
        info_list = []
        for name in self.player_names.get(room_id, []):
            ai_mode = self.player_ai_modes[room_id].get(name, False)
            info_list.append({"name": name, "ai_mode": ai_mode})
        return info_list

