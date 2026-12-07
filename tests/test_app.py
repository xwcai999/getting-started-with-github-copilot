"""Backend tests for the Mergington High School activities API."""

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_get_activities_returns_all_activities():
    """Arrange, Act, Assert: the activities endpoint lists every activity."""
    # Arrange
    expected_names = {
        "Chess Club",
        "Programming Class",
        "Gym Class",
        "Basketball Club",
        "Soccer Team",
        "Art Club",
        "Drama Club",
        "Debate Club",
        "Science Club",
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert set(response.json().keys()) == expected_names


def test_signup_for_activity_adds_participant():
    """Arrange, Act, Assert: signing up adds the student to the activity."""
    # Arrange
    activity = "Science Club"
    email = "test-student@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email in client.get("/activities").json()[activity]["participants"]


def test_signup_for_activity_twice_returns_error():
    """Arrange, Act, Assert: a student cannot register twice for one activity."""
    # Arrange
    activity = "Debate Club"
    email = "twice-student@mergington.edu"
    client.post(f"/activities/{activity}/signup", params={"email": email})

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_for_unknown_activity_returns_not_found():
    """Arrange, Act, Assert: signing up for a missing activity returns 404."""
    # Arrange
    activity = "No Such Club"
    email = "nobody@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_unregister_removes_participant():
    """Arrange, Act, Assert: unregistering removes the student."""
    # Arrange
    activity = "Art Club"
    email = "art-student@mergington.edu"
    client.post(f"/activities/{activity}/signup", params={"email": email})

    # Act
    response = client.delete(f"/activities/{activity}/unregister", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email not in client.get("/activities").json()[activity]["participants"]


def test_unregister_not_signed_up_returns_error():
    """Arrange, Act, Assert: unregistering a non-participant returns 400."""
    # Arrange
    activity = "Drama Club"
    email = "never-signed-up@mergington.edu"

    # Act
    response = client.delete(f"/activities/{activity}/unregister", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert "not signed up" in response.json()["detail"]
