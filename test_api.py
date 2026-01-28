"""Simple API test script."""
import requests
import json
from typing import Optional

BASE_URL = "http://localhost:8000"


def print_section(title: str):
    """Print section header."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


def test_health():
    """Test health endpoint."""
    print_section("Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print(json.dumps(response.json(), indent=2))
    return response.status_code == 200


def test_api_root():
    """Test API root endpoint."""
    print_section("API Root")
    response = requests.get(f"{BASE_URL}/api/v1/")
    print(json.dumps(response.json(), indent=2))
    return response.status_code == 200


def test_teams() -> Optional[str]:
    """Test teams endpoints."""
    print_section("Teams")

    # List teams
    response = requests.get(f"{BASE_URL}/api/v1/teams")
    teams = response.json()
    print(f"✓ Found {len(teams)} teams")

    if teams:
        team = teams[0]
        print(f"\nFirst team details:")
        print(f"  Name: {team['name']}")
        print(f"  ID: {team['id']}")
        print(f"  Description: {team.get('description', 'N/A')}")
        return team['id']
    else:
        print("⚠ No teams found. Run seed_data.py first.")
        return None


def test_agents(team_id: Optional[str] = None):
    """Test agents endpoints."""
    print_section("Agents")

    # List all agents
    response = requests.get(f"{BASE_URL}/api/v1/agents")
    agents = response.json()
    print(f"✓ Found {len(agents)} agents total")

    for agent in agents:
        print(f"  - {agent['name']} ({agent['employee_id']}) - Active: {agent['is_active']}")

    # Filter by team if provided
    if team_id:
        print(f"\nFiltering by team_id: {team_id}")
        response = requests.get(f"{BASE_URL}/api/v1/agents?team_id={team_id}")
        team_agents = response.json()
        print(f"✓ Found {len(team_agents)} agents in this team")

    return len(agents) > 0


def test_criteria():
    """Test criteria endpoints."""
    print_section("Criteria Templates")

    # List templates
    response = requests.get(f"{BASE_URL}/api/v1/criteria/templates")
    templates = response.json()
    print(f"✓ Found {len(templates)} criteria templates")

    if templates:
        for template in templates:
            print(f"\nTemplate: {template['name']}")
            print(f"  ID: {template['id']}")
            print(f"  Default: {template['is_default']}")
            print(f"  Items: {len(template['criteria_items'])}")

            for item in template['criteria_items']:
                print(f"    • {item['name']}")
                print(f"      Weight: {item['weight']}, Type: {item['scoring_type']}")

    return len(templates) > 0


def test_create_team():
    """Test creating a new team."""
    print_section("Create New Team")

    team_data = {
        "name": "Test Team",
        "description": "Created by test script"
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/teams",
        json=team_data
    )

    if response.status_code == 201:
        team = response.json()
        print(f"✓ Created team: {team['name']} (ID: {team['id']})")
        return team['id']
    else:
        print(f"✗ Failed to create team: {response.status_code}")
        print(response.text)
        return None


def test_update_team(team_id: str):
    """Test updating a team."""
    print_section("Update Team")

    update_data = {
        "description": "Updated by test script"
    }

    response = requests.put(
        f"{BASE_URL}/api/v1/teams/{team_id}",
        json=update_data
    )

    if response.status_code == 200:
        team = response.json()
        print(f"✓ Updated team: {team['name']}")
        print(f"  New description: {team['description']}")
        return True
    else:
        print(f"✗ Failed to update team: {response.status_code}")
        return False


def test_delete_team(team_id: str):
    """Test deleting a team."""
    print_section("Delete Team")

    response = requests.delete(f"{BASE_URL}/api/v1/teams/{team_id}")

    if response.status_code == 204:
        print(f"✓ Deleted team: {team_id}")
        return True
    else:
        print(f"✗ Failed to delete team: {response.status_code}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("  Agent Evaluation API - Test Suite")
    print("=" * 60)

    try:
        # Basic tests
        if not test_health():
            print("\n✗ Health check failed. Is the server running?")
            print("  Start server with: uvicorn app.main:app --reload")
            return

        test_api_root()

        # Test read operations
        team_id = test_teams()
        test_agents(team_id)
        test_criteria()

        # Test write operations
        new_team_id = test_create_team()
        if new_team_id:
            test_update_team(new_team_id)
            test_delete_team(new_team_id)

        print_section("Summary")
        print("✓ All tests completed!")
        print("\nNext steps:")
        print("  1. Open http://localhost:8000/docs for interactive API docs")
        print("  2. Try creating/updating/deleting resources")
        print("  3. See TESTING.md for more detailed testing guide")

    except requests.exceptions.ConnectionError:
        print("\n✗ Cannot connect to server.")
        print("  Make sure the server is running:")
        print("  uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
