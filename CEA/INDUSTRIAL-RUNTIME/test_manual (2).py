// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python3
"""Simple test runner for Industrial Runtime system."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported."""
    try:
        from runtime.types import RuntimeState, Event
        from runtime.fsm import Transition
        print("✓ types.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import types: {e}")
        return False

    try:
        from runtime.fsm import FiniteStateMachine
        print("✓ fsm.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import fsm: {e}")
        return False

    try:
        from runtime.event_sourcing import EventStore
        print("✓ event_sourcing.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import event_sourcing: {e}")
        return False

    try:
        from runtime.contracts import ServiceDefinition
        print("✓ contracts.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import contracts: {e}")
        return False

    try:
        from runtime.acl import AntiCorruptionLayer
        print("✓ acl.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import acl: {e}")
        return False

    try:
        from observability.metrics import RuntimeMetrics
        print("✓ metrics.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import metrics: {e}")
        return False

    return True

def test_basic_functionality():
    """Test basic functionality without external dependencies."""
    try:
        from runtime.types import RuntimeState, Event
        from runtime.fsm import Transition
        from enum import Enum

        # Test State enum
        assert RuntimeState.INIT == "init"
        assert RuntimeState.RUNNING == "running"
        print("✓ RuntimeState enum works")

        # Test Event creation
        event = Event(
            event_type="test",
            entity_id="test-entity",
            data={"key": "value"},
            source="test-source"
        )
        assert event.event_type == "test"
        assert event.entity_id == "test-entity"
        print("✓ Event creation works")

        # Test Transition creation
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

        return True
    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        return False

if __name__ == "__main__":
    print("Industrial Runtime System - Manual Test Runner")
    print("=" * 50)

    success = True

    print("\n1. Testing imports...")
    if not test_imports():
        success = False

    print("\n2. Testing basic functionality...")
    if not test_basic_functionality():
        success = False

    print("\n" + "=" * 50)
    if success:
        print("✓ All manual tests passed!")
        sys.exit(0)
    else:
        print("✗ Some tests failed!")
        sys.exit(1)