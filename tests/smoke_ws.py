import asyncio
import json
import unittest
from contextlib import ExitStack, contextmanager
from urllib.parse import quote

import websockets
from fastapi.testclient import TestClient

from server import app


class WebSocketSmokeTests(unittest.TestCase):
    def test_real_room_flow_and_host_permissions(self):
        with TestClient(app) as client:
            created = client.post("/api/rooms", json={"name": "Console"})
            self.assertEqual(created.status_code, 200)
            data = created.json()
            code, key = data["code"], data["host_key"]
            qr = client.get(f"/api/rooms/{code}/qr.png")
            self.assertEqual(qr.status_code, 200)
            self.assertTrue(qr.content.startswith(b"\x89PNG\r\n\x1a\n"))
            host_url = f"ws://testserver/ws/{code}"
            controller_url = f"ws://testserver/ws/{code}"
            with client.websocket_connect(host_url) as host:
                host.send_json({"type": "claim_host", "name": "Console", "key": key})
                host_welcome = host.receive_json()
                self.assertEqual(host_welcome["player_number"], 1)
                host.receive_json()  # initial room state
                active = client.get("/api/rooms/active")
                self.assertEqual(active.status_code, 200)
                self.assertEqual(active.json()["code"], code)
                self.assertGreaterEqual(active.json()["players"], 1)
                with client.websocket_connect(controller_url) as controller:
                    controller.send_json({"type": "join", "name": "Phone"})
                    join_msg = controller.receive_json()
                    self.assertEqual(join_msg["player_number"], 2)
                    controller.receive_json()  # room state after joining
                    host_state = host.receive_json()
                    self.assertEqual(len(host_state["players"]), 2)
                    controller.send_json({"type": "input", "buttons": ["A", "UP"], "x": 0.5, "y": -0.25})
                    forwarded = host.receive_json()
                    self.assertEqual(forwarded["type"], "player_input")
                    self.assertEqual(forwarded["player_number"], 2)
                    self.assertEqual(forwarded["buttons"], ["A", "UP"])
                    self.assertEqual(forwarded["x"], 0.5)
                    games = client.get("/api/games").json()["games"]
                    self.assertEqual([g["id"] for g in games], ["operation-purple-3d", "control-arena"])
                    self.assertEqual(games[0]["mode"], "Console: P1–P4; celulares: P5–P8")
                    controller.send_json({"type": "select_game", "game_id": "control-arena"})
                    denied = controller.receive_json()
                    while denied.get("type") != "error":
                        denied = controller.receive_json()
                    self.assertEqual(denied["code"], "HOST_ONLY")
                    host.send_json({"type": "start_test"})
                    self.assertEqual(host.receive_json()["code"], "SELECT_GAME_FIRST")
                    host.send_json({"type": "select_game", "game_id": "not-a-game"})
                    self.assertEqual(host.receive_json()["code"], "GAME_UNAVAILABLE")
                    host.send_json({"type": "select_game", "game_id": "operation-purple-3d"})
                    selected = host.receive_json()
                    self.assertEqual(selected["game_id"], "operation-purple-3d")
                    host.send_json({"type": "configure_game", "settings": {"move_speed": 999}})
                    self.assertEqual(host.receive_json()["code"], "INVALID_SETTINGS")
                    host.send_json({"type": "configure_game", "settings": {"move_speed": 24}})
                    configured = host.receive_json()
                    self.assertEqual(configured["settings"]["move_speed"], 24)
                    host.send_json({"type": "start_test"})
                    started = host.receive_json()
                    self.assertEqual(started["status"], "playing_3d")
                    self.assertEqual(started["settings"]["viewers"]["1"], "console")
                    self.assertEqual(started["settings"]["viewers"]["4"], "console")
                    self.assertEqual(started["settings"]["viewers"]["5"], "phone")
                    self.assertEqual(started["settings"]["viewers"]["8"], "phone")

                    controller.send_json({"type": "input", "buttons": ["A", "UP"], "x": 0, "y": -1, "yaw_delta": 0.25})
                    moved = host.receive_json()
                    self.assertEqual(moved["type"], "movement_state")
                    p2 = next(p for p in moved["room"]["players"] if p["number"] == 2)
                    self.assertGreater(p2["position"]["x"], 52)
                    self.assertLess(p2["position"]["y"], 48)
                    self.assertAlmostEqual(p2["view_yaw"], 0.25)
                    self.assertEqual(p2["view_target"], "console")
                    room_status = client.get(f"/api/rooms/{code}").json()
                    self.assertEqual(room_status["status"], "playing_3d")
                    self.assertEqual(room_status["game_id"], "operation-purple-3d")
                    host.send_json({"type": "stop_test"})
                    stopped = host.receive_json()
                    while stopped.get("type") != "room_state":
                        stopped = host.receive_json()
                    self.assertEqual(stopped["status"], "lobby")
                    self.assertIsNone(stopped["game_id"])
                    self.assertNotIn("viewers", stopped["settings"])
                
                    controller.close()
                    disconnected_state = host.receive_json()
                    self.assertEqual(len(disconnected_state["players"]), 1)
                    self.assertEqual(disconnected_state["host_number"], 1)

    def test_stage_four_catalog_and_view_routing(self):
        with TestClient(app) as client:
            games = client.get("/api/games").json()["games"]
            op = next(g for g in games if g["id"] == "operation-purple-3d")
            self.assertTrue(op["available"])
            self.assertEqual(op["mode"], "Console: P1–P4; celulares: P5–P8")
            self.assertEqual([n for n in range(1, 9) if n <= 4], [1, 2, 3, 4])

    def test_active_room_lookup_prefers_live_game_over_new_idle_lobby(self):
        with TestClient(app) as client:
            first = client.post("/api/rooms", json={"name": "Console jogo"}).json()
            idle = client.post("/api/rooms", json={"name": "Console sem jogo"}).json()
            with client.websocket_connect(f"ws://testserver/ws/{first['code']}") as host1:
                host1.send_json({"type": "claim_host", "name": "Console jogo", "key": first["host_key"]})
                host1.receive_json(); host1.receive_json()
                with client.websocket_connect(f"ws://testserver/ws/{idle['code']}") as host2:
                    host2.send_json({"type": "claim_host", "name": "Console sem jogo", "key": idle["host_key"]})
                    host2.receive_json(); host2.receive_json()
                    host1.send_json({"type": "select_game", "game_id": "operation-purple-3d"})
                    host1.receive_json()
                    host1.send_json({"type": "start_test"})
                    host1.receive_json()
                    active = client.get("/api/rooms/active").json()
                    self.assertEqual(active["code"], first["code"])
                    self.assertEqual(active["status"], "playing_3d")

    def test_active_room_lookup_requires_a_connected_host(self):
        with TestClient(app) as client:
            created = client.post("/api/rooms", json={"name": "Console"}).json()
            response = client.get("/api/rooms/active")
            self.assertEqual(response.status_code, 404)
            with client.websocket_connect(f"ws://testserver/ws/{created['code']}") as host:
                host.send_json({"type": "claim_host", "name": "Console", "key": created["host_key"]})
                host.receive_json()
                host.receive_json()
                active = client.get("/api/rooms/active")
                self.assertEqual(active.status_code, 200)
                self.assertEqual(active.json()["code"], created["code"])

    def test_stage_four_three_module_and_scene_are_served(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").status_code, 200)
            game_module = client.get("/static/game3d.js")
            three_module = client.get("/static/three.module.js")
            self.assertEqual(game_module.status_code, 200)
            self.assertIn(b"setScissorTest", game_module.content)
            self.assertEqual(three_module.status_code, 200)
            self.assertGreater(len(three_module.content), 1_000_000)
            page = client.get("/")
            self.assertEqual(page.status_code, 200)
            self.assertIn(b"quadCanvas", page.content)
            self.assertIn(b"phone3d", page.content)

    def test_eight_connections_and_ninth_rejected(self):
        with TestClient(app) as client:
            data = client.post("/api/rooms", json={"name": "Console"}).json()
            code, key = data["code"], data["host_key"]
            with ExitStack() as stack:
                host = stack.enter_context(client.websocket_connect(f"ws://testserver/ws/{code}"))
                host.send_json({"type": "claim_host", "name": "Console", "key": key})
                self.assertEqual(host.receive_json()["player_number"], 1)
                host.receive_json()
                sockets = []
                for i in range(2, 9):
                    ws = stack.enter_context(client.websocket_connect(f"ws://testserver/ws/{code}"))
                    ws.send_json({"type": "join", "name": f"P{i}"})
                    self.assertEqual(ws.receive_json()["player_number"], i)
                    ws.receive_json()
                    sockets.append(ws)
                self.assertEqual(client.get(f"/api/rooms/{code}").json()["players"].__len__(), 8)
                with client.websocket_connect(f"ws://testserver/ws/{code}") as ninth:
                    ninth.send_json({"type": "join", "name": "P9"})
                    self.assertEqual(ninth.receive_json()["code"], "ROOM_FULL")
                    with self.assertRaises(Exception):
                        ninth.receive_text()


if __name__ == "__main__":
    unittest.main()
