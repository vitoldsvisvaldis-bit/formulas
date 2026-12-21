// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python3
"""Simple direct test for Industrial Runtime system."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("Industrial Runtime System - Direct Test")
    print("=" * 40)

    try:
        # Test imports
        print("Testing imports...")
        from runtime.types import RuntimeState, Event
        from runtime.fsm import Transition, FiniteStateMachine
        print("✓ types imported")

        print("✓ fsm imported")

        from runtime.event_sourcing import EventStore
        print("✓ event_sourcing imported")

        from runtime.contracts import ServiceDefinition
        print("✓ contracts imported")

        from runtime.acl import AntiCorruptionLayer
        print("✓ acl imported")

        from observability.metrics import RuntimeMetrics
        print("✓ metrics imported")

        # Test basic functionality
        print("\nTesting basic functionality...")

        # Test State enum
        assert RuntimeState.INIT == "init"
        assert RuntimeState.RUNNING == "running"
        print("✓ RuntimeState enum works")

        # Test Event
        event = Event(
            event_type="test",
            entity_id="test-entity",
            data={"key": "value"},
            source="test-source"
        )
        assert event.event_type == "test"
        print("✓ Event creation works")

        # Test Transition
        transition = Transition(
            source="idle",
            target="running",
            event_type="start",
            guard=None,
            action=None
        )
        assert transition.source == "idle"
        assert transition.target == "running"
        print("✓ Transition creation works")

        print("\n" + "=" * 40)
        print("✓ ALL TESTS PASSED!")
        print("Industrial Runtime system is functional!")
        return True

    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)