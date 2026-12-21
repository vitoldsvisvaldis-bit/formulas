import unittest

from src.runtime.event_sourcing import EventStore
from src.runtime.types import Event


def make_event(entity_id, value, event_id=None):
    fields = {
        "event_type": "device.telemetry",
        "entity_id": entity_id,
        "data": {"value": value},
        "source": "test",
    }
    if event_id is not None:
        fields["event_id"] = event_id
    return Event(**fields)


class EventStoreBaselineTests(unittest.IsolatedAsyncioTestCase):
    async def test_duplicate_event_is_idempotent_and_queries_are_copies(self):
        store = EventStore()
        event = make_event("sensor-1", 1)
        await store.append(event)
        await store.append(event)

        returned = await store.get_events()
        returned.clear()

        self.assertEqual(store.get_metrics()["total_events"], 1)
        self.assertEqual(await store.get_events(limit=0), [])

    async def test_replay_resumes_after_snapshot_sequence(self):
        store = EventStore()
        first = make_event("sensor-1", 1)
        second = make_event("sensor-1", 2)
        await store.append(first)
        await store.create_snapshot("sensor-1", {"value": 1}, at_event_sequence=1)
        await store.append(second)

        state = await store.replay_entity_state(
            "sensor-1",
            lambda current, event: {"value": current.get("value", 0) + event.data["value"]},
        )

        self.assertEqual(state, {"value": 3})

    async def test_snapshot_rejects_future_sequence(self):
        store = EventStore()
        with self.assertRaises(ValueError):
            await store.create_snapshot("sensor-1", {}, at_event_sequence=1)


if __name__ == "__main__":
    unittest.main()
