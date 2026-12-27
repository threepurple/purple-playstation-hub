from __future__ import annotations

import asyncio
import io
import json
import math
import os
import re
import secrets
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import qrcode
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).parent
ROOM_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
MAX_PLAYERS = 8
HEARTBEAT_TIMEOUT = 35
GAMES = {
    "operation-purple-3d": {
        "id": "operation-purple-3d",
        "title": "OPERATION PURPLE · Patrulha da Vila",
        "description": "Protótipo local 3D procedural. Câmeras P1–P4 no console e visão de P5–P8 no próprio celular.",
        "players_min": 1,
        "players_max": 8,
        "genre": "Ação cooperativa · protótipo 3D",
        "mode": "Console: P1–P4; celulares: P5–P8",
        "available": True,
        "build": "stage-4-procedural-3d-prototype",
    },
    "control-arena": {
        "id": "control-arena",
        "title": "Purple Control Arena",
        "description": "Campo de teste multiplayer para validar movimento e comandos dos celulares.",
        "players_min": 1,
        "players_max": 8,
        "genre": "Teste de controles",
        "mode": "Solo ou multiplayer",
        "available": True,
        "build": "stage-2-test-field",
    }
}


@dataclass
class Player:
    number: int
    name: str
    role: str
    connected_at: float = field(default_factory=time.time)
    websocket: WebSocket | None = field(default=None, repr=False, compare=False)
    input_state: dict[str, Any] = field(default_factory=dict)
    view_yaw: float = 0.0
    position: dict[str, float] = field(default_factory=lambda: {"x": 50.0, "y": 50.0})

    def public(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "name": self.name,
            "role": self.role,
            "connected": self.websocket is not None,
            "position": self.position,
            "view_yaw": self.view_yaw,
            "input": self.input_state,
            "view_target": "console" if self.number <= 4 else "phone",
        }


@dataclass
class Room:
    code: str
    host_number: int
    host_key: str
    host_reserved: bool = True
    host_claimed: bool = False
    players: dict[int, Player] = field(default_factory=dict)
    status: str = "lobby"
    game_id: str | None = None
    settings: dict[str, Any] = field(default_factory=lambda: {"move_speed": 24})
    last_input_at: dict[int, float] = field(default_factory=dict)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)

    def snapshot(self) -> dict[str, Any]:
        return {
            "type": "room_state",
            "code": self.code,
            "host_number": self.host_number,
            "status": self.status,
            "game_id": self.game_id,
            "settings": self.settings,
            "players": [self.players[n].public() for n in sorted(self.players)],
            "max_players": MAX_PLAYERS,
        }


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, Room] = {}
        self.lock = asyncio.Lock()

    @staticmethod
    def clean_name(name: str) -> str:
        cleaned = " ".join(re.sub(r"[^\w .-]", "", name, flags=re.UNICODE).split())[:20]
        return cleaned or "Jogador"

    def _new_code(self) -> str:
        for _ in range(100):
            code = "".join(secrets.choice(ROOM_ALPHABET) for _ in range(6))
            if code not in self.rooms:
                return code
        raise RuntimeError("Could not allocate unique room code")

    async def create_room(self, name: str) -> tuple[Room, Player]:
        async with self.lock:
            code = self._new_code()
            room = Room(code=code, host_number=1, host_key=secrets.token_urlsafe(24))
            player = Player(number=1, name=self.clean_name(name), role="host")
            room.players[1] = player
            self.rooms[code] = room
            return room, player

    async def get_room(self, code: str) -> Room | None:
        async with self.lock:
            return self.rooms.get(code.upper())

    async def join(self, room: Room, name: str, host_key: str | None = None) -> Player | None:
        async with room.lock:
            if room.status == "closed":
                return None
            if host_key is not None:
                if not isinstance(host_key, str) or not secrets.compare_digest(host_key, room.host_key) or room.host_claimed:
                    return None
                player = room.players.get(1)
                if player is None:
                    return None
                room.host_reserved = False
                room.host_claimed = True
                player.name = self.clean_name(name)
                return player
            if room.host_reserved:
                return None
            if len(room.players) >= MAX_PLAYERS:
                return None
            number = next((n for n in range(1, MAX_PLAYERS + 1) if n not in room.players), None)

            if number is None:
                return None
            player = Player(number=number, name=self.clean_name(name), role="host" if number == room.host_number else "player", position={"x": 12.0 + ((number - 1) % 4) * 25.0, "y": 20.0 + ((number - 1) // 4) * 55.0})
            room.players[number] = player
            return player

    async def remove(self, room: Room, number: int) -> None:
        async with room.lock:
            room.players.pop(number, None)
            room.last_input_at.pop(number, None)
            if not room.players:
                room.status = "closed"
                async with self.lock:
                    if self.rooms.get(room.code) is room:
                        del self.rooms[room.code]
                return
            if room.host_number == number:
                if room.status in {"playing", "test_playing", "playing_3d"}:
                    room.status = "paused"
                room.host_number = min(room.players)
                for p in room.players.values():
                    p.role = "host" if p.number == room.host_number else "player"

    async def broadcast(self, room: Room, payload: dict[str, Any]) -> None:
        message = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        async with room.lock:
            sockets = [p.websocket for p in room.players.values() if p.websocket is not None]
        if sockets:
            await asyncio.gather(*(self._safe_send(ws, message) for ws in sockets), return_exceptions=True)

    @staticmethod
    async def _safe_send(ws: WebSocket, message: str) -> None:
        try:
            await ws.send_text(message)
        except Exception:
            pass

    async def publish_state(self, room: Room) -> None:
        await self.broadcast(room, room.snapshot())


manager = RoomManager()


class CreateRoomRequest(BaseModel):
    name: str = Field(default="Anfitrião", max_length=40)


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield


app = FastAPI(title="Purple PlayStation Hub", version="0.4.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    return HTMLResponse((BASE_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/showroom.html", response_class=HTMLResponse)
async def showroom() -> HTMLResponse:
    """Serve the local GLB inspection tool alongside the LAN game."""
    return HTMLResponse((BASE_DIR / "showroom.html").read_text(encoding="utf-8"))


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"ok": True, "rooms": len(manager.rooms), "stage": 4}


@app.get("/api/games")
async def games() -> dict[str, Any]:
    return {"games": list(GAMES.values())}


@app.post("/api/rooms")
async def create_room(request: CreateRoomRequest) -> dict[str, Any]:
    room, _ = await manager.create_room(request.name)
    return {"code": room.code, "host_number": 1, "host_key": room.host_key, "room": room.snapshot()}


@app.get("/api/rooms/active")
async def latest_active_room() -> dict[str, Any]:
    """Return the most recently created room with a live connected player for one-tap joining."""
    async with manager.lock:
        rooms = list(manager.rooms.values())
    for room in reversed(rooms):
        async with room.lock:
            connected = any(player.websocket is not None for player in room.players.values())
            if connected and room.status in {"test_playing", "playing_3d", "playing", "paused"} and len(room.players) < MAX_PLAYERS:
                return {"code": room.code, "status": room.status, "players": len(room.players)}
    for room in reversed(rooms):
        async with room.lock:
            connected = any(player.websocket is not None for player in room.players.values())
            if connected and room.status == "lobby" and len(room.players) < MAX_PLAYERS:
                return {"code": room.code, "status": room.status, "players": len(room.players)}
    raise HTTPException(status_code=404, detail="Nenhuma sala aberta agora")


@app.get("/api/rooms/{code}")
async def room_info(code: str) -> dict[str, Any]:
    room = await manager.get_room(code)
    if room is None:
        raise HTTPException(status_code=404, detail="Sala não encontrada")
    async with room.lock:
        return room.snapshot()


def controller_join_url(origin: str, base_path: str, code: str) -> str:
    origin = origin.rstrip("/")
    base_path = base_path.rstrip("/")
    return f"{origin}{base_path}/?mode=controller&room={code}"


@app.get("/api/rooms/{code}/qr.png")
async def room_qr(code: str, request: Request) -> Response:
    room = await manager.get_room(code)
    if room is None:
        raise HTTPException(status_code=404, detail="Sala não encontrada")
    origin = os.getenv("PUBLIC_BASE_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    base_path = request.scope.get("root_path", "")
    join_url = controller_join_url(origin, base_path, room.code)
    image = qrcode.make(join_url)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return Response(buffer.getvalue(), media_type="image/png", headers={"Cache-Control": "no-store"})


@app.websocket("/ws/{code}")
async def websocket_room(websocket: WebSocket, code: str) -> None:
    await websocket.accept()
    room = await manager.get_room(code)
    if room is None:
        await websocket.send_json({"type": "error", "code": "ROOM_NOT_FOUND", "message": "Sala não encontrada."})
        await websocket.close(code=4404)
        return
    try:
        first_raw = await asyncio.wait_for(websocket.receive_text(), timeout=8)
        first = json.loads(first_raw)
    except (asyncio.TimeoutError, json.JSONDecodeError):
        await websocket.send_json({"type": "error", "code": "HANDSHAKE_REQUIRED", "message": "Envie a identificação do controle ao conectar."})
        await websocket.close(code=4400)
        return
    if not isinstance(first, dict) or first.get("type") not in {"join", "claim_host"}:
        await websocket.send_json({"type": "error", "code": "HANDSHAKE_REQUIRED"})
        await websocket.close(code=4400)
        return
    name = str(first.get("name", "Jogador"))
    host_key = first.get("key") if first.get("type") == "claim_host" else None
    player = await manager.join(room, name, host_key)
    if player is None:
        async with room.lock:
            host_waiting = room.host_reserved
            room_full = len(room.players) >= MAX_PLAYERS
        code_value = "HOST_AUTH_REQUIRED" if host_waiting else "ROOM_FULL" if room_full else "ROOM_UNAVAILABLE"
        message_value = "Conexão de anfitrião inválida." if host_waiting else "Sala cheia (máximo 8 jogadores)." if room_full else "Não foi possível entrar na sala."
        await websocket.send_json({"type": "error", "code": code_value, "message": message_value})
        await websocket.close(code=4403 if host_waiting else 4409)
        return

    player.websocket = websocket
    async with room.lock:
        player.role = "host" if player.number == room.host_number else "player"
        welcome = {"type": "welcome", "player_number": player.number, "role": player.role, "room": room.snapshot()}
    await websocket.send_json(welcome)
    await manager.publish_state(room)

    try:
        while True:
            try:
                raw = await asyncio.wait_for(websocket.receive_text(), timeout=HEARTBEAT_TIMEOUT)
            except asyncio.TimeoutError:
                await websocket.close(code=4408, reason="Heartbeat expirado")
                break
            if len(raw) > 16_384:
                await websocket.send_json({"type": "error", "code": "MESSAGE_TOO_LARGE"})
                continue
            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "code": "INVALID_JSON"})
                continue
            if not isinstance(message, dict):
                await websocket.send_json({"type": "error", "code": "INVALID_MESSAGE"})
                continue
            kind = message.get("type")
            if kind == "ping":
                await websocket.send_json({"type": "pong", "at": time.time()})
            elif kind == "input":
                buttons = message.get("buttons", [])
                if not isinstance(buttons, list) or len(buttons) > 32:
                    await websocket.send_json({"type": "error", "code": "INVALID_INPUT"})
                    continue
                try:
                    x = float(message.get("x", 0))
                    y = float(message.get("y", 0))
                    yaw_delta = float(message.get("yaw_delta", 0))
                except (TypeError, ValueError):
                    await websocket.send_json({"type": "error", "code": "INVALID_INPUT"})
                    continue
                if not math.isfinite(x) or not math.isfinite(y) or not math.isfinite(yaw_delta):
                    await websocket.send_json({"type": "error", "code": "INVALID_INPUT"})
                    continue
                now = time.monotonic()
                async with room.lock:
                    previous = room.last_input_at.get(player.number, now)
                    dt = min(max(now - previous, 0.0), 0.12)
                    room.last_input_at[player.number] = now
                    sx, sy = max(-1.0, min(1.0, x)), max(-1.0, min(1.0, y))
                    valid_buttons = {"A", "B", "X", "Y", "L1", "R1", "UP", "DOWN", "LEFT", "RIGHT", "START", "SELECT"}
                    safe_buttons = [str(b) for b in buttons if str(b) in valid_buttons]
                    safe_yaw = max(-1.0, min(1.0, yaw_delta))
                    player.input_state = {"buttons": safe_buttons, "x": sx, "y": sy, "yaw_delta": safe_yaw}
                    if room.status in {"test_playing", "playing_3d"}:
                        if room.status == "playing_3d":
                            player.view_yaw = (player.view_yaw + safe_yaw) % (math.pi * 2)
                        speed = float(room.settings.get("move_speed", 24))
                        angle = player.view_yaw if room.status == "playing_3d" else 0.0
                        dx = sx * math.cos(angle) + sy * math.sin(angle)
                        dy = sy * math.cos(angle) - sx * math.sin(angle)
                        player.position["x"] = max(2.0, min(98.0, player.position["x"] + dx * speed * dt))
                        player.position["y"] = max(3.0, min(97.0, player.position["y"] + dy * speed * dt))
                    state = room.snapshot()
                    active = room.status in {"test_playing", "playing_3d"}
                if active:
                    await manager.broadcast(room, {"type": "movement_state", "room": state})
                await manager.broadcast(room, {"type": "player_input", "player_number": player.number, **player.input_state})
            elif kind == "settings":
                async with room.lock:
                    if player.number != room.host_number:
                        await websocket.send_json({"type": "error", "code": "HOST_ONLY"})
                        continue
                    data = message.get("settings", {})
                    if not isinstance(data, dict):
                        await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                        continue
                    room.settings.update({k: v for k, v in data.items() if k in {"friendly_fire", "limit_minutes", "map"}})
                await manager.publish_state(room)
            elif kind == "select_game":
                game_id = message.get("game_id")
                async with room.lock:
                    if player.number != room.host_number:
                        await websocket.send_json({"type": "error", "code": "HOST_ONLY"})
                        continue
                    if game_id not in GAMES or not GAMES[game_id]["available"]:
                        await websocket.send_json({"type": "error", "code": "GAME_UNAVAILABLE"})
                        continue
                    if room.status != "lobby":
                        await websocket.send_json({"type": "error", "code": "GAME_ALREADY_RUNNING"})
                        continue
                    room.game_id = game_id
                await manager.publish_state(room)
            elif kind == "configure_game":
                data = message.get("settings", {})
                if not isinstance(data, dict):
                    await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                    continue
                async with room.lock:
                    if player.number != room.host_number:
                        await websocket.send_json({"type": "error", "code": "HOST_ONLY"})
                        continue
                    if room.status != "lobby" or room.game_id is None:
                        await websocket.send_json({"type": "SELECT_GAME_FIRST"})
                        continue
                    allowed_keys = {"move_speed", "camera_mode"}
                    if set(data) - allowed_keys:
                        await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                        continue
                    if "camera_mode" in data:
                        if data["camera_mode"] not in {"third_person", "first_person"}:
                            await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                            continue
                        room.settings["camera_mode"] = data["camera_mode"]
                    if "move_speed" in data:
                        try:
                            speed = int(data["move_speed"])
                            if isinstance(data["move_speed"], bool):
                                raise ValueError("boolean is not a speed")
                        except (TypeError, ValueError):
                            await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                            continue
                        if not 12 <= speed <= 48:
                            await websocket.send_json({"type": "error", "code": "INVALID_SETTINGS"})
                            continue
                        room.settings["move_speed"] = speed
                await manager.publish_state(room)
            elif kind == "start_test":
                async with room.lock:
                    if player.number != room.host_number:
                        await websocket.send_json({"type": "error", "code": "HOST_ONLY"})
                        continue
                    game = GAMES.get(room.game_id or "")
                    connected = sum(1 for p in room.players.values() if p.websocket is not None)
                    if not game or not game["available"]:
                        await websocket.send_json({"type": "error", "code": "SELECT_GAME_FIRST"})
                        continue
                    if connected < game["players_min"]:
                        await websocket.send_json({"type": "error", "code": "NOT_ENOUGH_PLAYERS", "required": game["players_min"], "connected": connected})
                        continue
                    if room.game_id == "operation-purple-3d":
                        room.settings["viewers"] = {str(n): ("console" if n <= 4 else "phone") for n in range(1, 9)}
                    room.status = "playing_3d" if room.game_id == "operation-purple-3d" else "test_playing"
                    for p in room.players.values():
                        if p.number <= 4:
                            p.position = {"x": 50.0 + ((p.number - 1) % 2) * 4, "y": 48.0 + ((p.number - 1) // 2) * 4}
                        else:
                            p.position = {"x": 70.0 + ((p.number - 5) % 2) * 4, "y": 48.0 + ((p.number - 5) // 2) * 4}
                        p.view_yaw = 0.0
                await manager.publish_state(room)
            elif kind == "stop_test":
                async with room.lock:
                    if player.number != room.host_number:
                        await websocket.send_json({"type": "error", "code": "HOST_ONLY"})
                        continue
                    room.status = "lobby"
                    room.game_id = None
                    room.settings.pop("viewers", None)
                    for p in room.players.values():
                        p.position = {"x": 50.0 + ((p.number - 1) % 4) * 2, "y": 50.0 + ((p.number - 1) // 4) * 2}
                        p.view_yaw = 0.0
                await manager.publish_state(room)
            else:
                await websocket.send_json({"type": "error", "code": "UNKNOWN_MESSAGE"})
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        await manager.remove(room, player.number)
        if room.code in manager.rooms:
            await manager.publish_state(room)


@app.get("/favicon.ico")
async def favicon() -> Response:
    return Response(status_code=204)
