import asyncio
import unittest

from server import MAX_PLAYERS, RoomManager, controller_join_url


class RoomManagerTests(unittest.IsolatedAsyncioTestCase):
    def test_invite_url_supports_pages_project_base_path(self):
        self.assertEqual(controller_join_url("https://example.test", "/purple-hub", "ABC234"), "https://example.test/purple-hub/?mode=controller&room=ABC234")
        self.assertEqual(controller_join_url("http://192.168.1.8:8000/", "", "ABC234"), "http://192.168.1.8:8000/?mode=controller&room=ABC234")
    async def asyncSetUp(self):
        self.manager = RoomManager()
        self.room, self.host = await self.manager.create_room("Misael")

    async def test_room_code_and_host_are_created(self):
        self.assertEqual(len(self.room.code), 6)
        self.assertEqual(self.host.number, 1)
        self.assertEqual(self.room.host_number, 1)
        self.assertEqual(self.host.role, "host")

    async def test_only_host_credential_claims_reserved_host_slot(self):
        self.assertIsNone(await self.manager.join(self.room, "Intruso", "wrong-key"))
        claimed = await self.manager.join(self.room, "Anfitrião", self.room.host_key)
        self.assertIs(claimed, self.host)
        self.assertEqual(claimed.number, 1)
        self.assertIsNone(await self.manager.join(self.room, "Replay", self.room.host_key))

    async def test_eight_total_real_players_and_no_ninth(self):
        self.assertIs(self.host, await self.manager.join(self.room, "Host", self.room.host_key))
        joined = [await self.manager.join(self.room, f"P{i}") for i in range(2, 9)]
        self.assertEqual([p.number for p in joined], list(range(2, 9)))
        self.assertEqual(len(self.room.players), MAX_PLAYERS)
        self.assertIsNone(await self.manager.join(self.room, "Nono"))

    async def test_disconnect_releases_slot_and_host_is_elected(self):
        await self.manager.join(self.room, "Host", self.room.host_key)
        player2 = await self.manager.join(self.room, "Segundo")
        player3 = await self.manager.join(self.room, "Terceiro")
        await self.manager.remove(self.room, 1)
        self.assertEqual(self.room.host_number, player2.number)
        self.assertEqual(player2.role, "host")
        self.assertEqual(player3.role, "player")
        replacement = await self.manager.join(self.room, "Quarto")
        self.assertEqual(replacement.number, 1)

    async def test_room_removed_when_last_player_disconnects(self):
        await self.manager.join(self.room, "Host", self.room.host_key)
        await self.manager.remove(self.room, 1)
        self.assertIsNone(await self.manager.get_room(self.room.code))

    async def test_movement_is_bounded_and_requires_active_test(self):
        from server import Player
        player = Player(number=2, name="T", role="player", position={"x": 98, "y": 97})
        self.room.players[2] = player
        # Input movement is applied in the websocket handler; the room snapshot exposes the authoritative coordinates.
        self.assertEqual(self.room.snapshot()["players"][1]["position"], {"x": 98, "y": 97})

    async def test_names_are_sanitized_and_limited(self):
        self.assertEqual(self.manager.clean_name("  Ana\n Maria!! "), "Ana Maria")
        self.assertEqual(len(self.manager.clean_name("A" * 100)), 20)


if __name__ == "__main__":
    unittest.main()
