// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Test sample API calls for AgTech Platform
"""

import requests
import json
from pprint import pprint

BASE_URL = "http://localhost:8000/api"

def test_list_entities():
    """Test listing all entities"""
    print("\n📋 TEST: List Entities")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities?limit=10")
    print(f"Status: {response.status_code}")
    print(f"Count: {len(response.json())}")
    if response.json():
        print("First entity:")
        pprint(response.json()[0])

def test_search_entities():
    """Test searching entities"""
    print("\n🔍 TEST: Search Entities")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities?search=blue")
    print(f"Status: {response.status_code}")
    print(f"Found: {len(response.json())} results")
    if response.json():
        for entity in response.json():
            print(f"  • {entity['name']} ({entity['rarity']})")

def test_filter_by_school():
    """Test filtering by school"""
    print("\n🎓 TEST: Filter by School")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities?school=Skunk")
    print(f"Status: {response.status_code}")
    print(f"Skunk school: {len(response.json())} results")
    for entity in response.json():
        print(f"  • {entity['name']}")

def test_filter_by_rarity():
    """Test filtering by rarity"""
    print("\n💎 TEST: Filter by Rarity")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities?rarity=Legendary")
    print(f"Status: {response.status_code}")
    print(f"Legendary rarity: {len(response.json())} results")
    for entity in response.json():
        print(f"  • {entity['name']}")

def test_create_entity():
    """Test creating a new entity"""
    print("\n➕ TEST: Create Entity")
    print("=" * 50)
    entity = {
        "name": "Test Strain",
        "type": "genetics",
        "school": "Tropical",
        "generation": "F1",
        "rarity": "Common",
        "description": "Test entity for API validation",
        "breeder": "Test Breeder"
    }
    response = requests.post(f"{BASE_URL}/entities", json=entity)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Created entity ID: {result['id']}")
        print(f"Name: {result['name']}")
        print(f"Rarity: {result['rarity']}")
        return result['id']
    else:
        print("Error:", response.text)
        return None

def test_get_entity(entity_id):
    """Test getting single entity"""
    print(f"\n📖 TEST: Get Entity {entity_id}")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities/{entity_id}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        entity = response.json()
        print(f"Name: {entity['name']}")
        print(f"Type: {entity['type']}")
        print(f"School: {entity['school']}")
        print(f"Rarity: {entity['rarity']}")

def test_update_entity(entity_id):
    """Test updating entity"""
    print(f"\n✏️  TEST: Update Entity {entity_id}")
    print("=" * 50)
    update = {
        "rarity": "Epic",
        "is_featured": True
    }
    response = requests.put(f"{BASE_URL}/entities/{entity_id}", json=update)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        entity = response.json()
        print(f"Updated rarity: {entity['rarity']}")
        print(f"Featured: {entity['is_featured']}")

def test_get_filters():
    """Test getting filters"""
    print("\n🔽 TEST: Get Filters")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/filters")
    print(f"Status: {response.status_code}")
    print(f"Filters: {len(response.json())}")
    for filter_cfg in response.json():
        print(f"  • {filter_cfg['name']}: {', '.join(filter_cfg['values'][:3])}...")

def test_get_categories():
    """Test getting categories"""
    print("\n📁 TEST: Get Categories")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/categories")
    print(f"Status: {response.status_code}")
    print(f"Categories: {len(response.json())}")
    for cat in response.json():
        print(f"  • {cat['name']} ({cat['slug']})")

def test_get_growth_phases(entity_id):
    """Test getting growth phases"""
    print(f"\n🌱 TEST: Get Growth Phases for Entity {entity_id}")
    print("=" * 50)
    response = requests.get(f"{BASE_URL}/entities/{entity_id}/phases")
    print(f"Status: {response.status_code}")
    print(f"Phases: {len(response.json())}")
    for phase in response.json():
        print(f"  • {phase['phase_name']} ({phase['duration_days']} days)")

def test_delete_entity(entity_id):
    """Test deleting entity"""
    print(f"\n🗑️  TEST: Delete Entity {entity_id}")
    print("=" * 50)
    response = requests.delete(f"{BASE_URL}/entities/{entity_id}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Entity deleted successfully")

def test_health():
    """Test health endpoint"""
    print("\n❤️  TEST: Health Check")
    print("=" * 50)
    response = requests.get("http://localhost:8000/health")
    print(f"Status: {response.status_code}")
    pprint(response.json())

if __name__ == '__main__':
    print("\n" + "=" * 50)
    print("🧬 AgTech Platform — API Test Suite")
    print("=" * 50)
    
    try:
        # Test basic endpoints
        test_health()
        test_list_entities()
        test_search_entities()
        test_filter_by_school()
        test_filter_by_rarity()
        test_get_filters()
        test_get_categories()
        
        # Test CRUD operations
        print("\n" + "=" * 50)
        print("Testing CRUD Operations")
        print("=" * 50)
        
        entity_id = test_create_entity()
        if entity_id:
            test_get_entity(entity_id)
            test_update_entity(entity_id)
            test_get_growth_phases(1)  # Test with first entity
            test_delete_entity(entity_id)
        
        print("\n" + "=" * 50)
        print("✅ All tests completed!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to API at http://localhost:8000")
        print("   Make sure the backend is running:")
        print("   cd backend && python -m uvicorn main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")
