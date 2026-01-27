import pytest


def test_get_activities(client, reset_activities):
    """Test retrieving all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Tennis Club" in data
    assert "Basketball Team" in data
    assert len(data) == 9


def test_get_activities_structure(client, reset_activities):
    """Test that activities have the correct structure"""
    response = client.get("/activities")
    data = response.json()
    activity = data["Tennis Club"]
    
    assert "description" in activity
    assert "schedule" in activity
    assert "max_participants" in activity
    assert "participants" in activity
    assert isinstance(activity["participants"], list)


def test_get_activity_with_participants(client, reset_activities):
    """Test that activities include their participants"""
    response = client.get("/activities")
    data = response.json()
    
    tennis = data["Tennis Club"]
    assert "alex@mergington.edu" in tennis["participants"]
    
    basketball = data["Basketball Team"]
    assert "james@mergington.edu" in basketball["participants"]
    assert "marcus@mergington.edu" in basketball["participants"]


def test_signup_for_activity_success(client, reset_activities):
    """Test successfully signing up for an activity"""
    response = client.post(
        "/activities/Tennis Club/signup?email=newstudent@mergington.edu"
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "newstudent@mergington.edu" in data["message"]
    
    # Verify participant was added
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert "newstudent@mergington.edu" in activities["Tennis Club"]["participants"]


def test_signup_for_nonexistent_activity(client, reset_activities):
    """Test signing up for a nonexistent activity"""
    response = client.post(
        "/activities/Nonexistent Club/signup?email=student@mergington.edu"
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "Activity not found" in data["detail"]


def test_signup_already_registered(client, reset_activities):
    """Test signing up a student who is already registered"""
    response = client.post(
        "/activities/Tennis Club/signup?email=alex@mergington.edu"
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "already signed up" in data["detail"]


def test_unregister_success(client, reset_activities):
    """Test successfully unregistering from an activity"""
    response = client.delete(
        "/activities/Tennis Club/unregister?email=alex@mergington.edu"
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "Unregistered" in data["message"]
    
    # Verify participant was removed
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert "alex@mergington.edu" not in activities["Tennis Club"]["participants"]


def test_unregister_not_registered(client, reset_activities):
    """Test unregistering a student who is not registered"""
    response = client.delete(
        "/activities/Tennis Club/unregister?email=notregistered@mergington.edu"
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "not registered" in data["detail"]


def test_unregister_from_nonexistent_activity(client, reset_activities):
    """Test unregistering from a nonexistent activity"""
    response = client.delete(
        "/activities/Nonexistent Club/unregister?email=student@mergington.edu"
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "Activity not found" in data["detail"]


def test_signup_multiple_students(client, reset_activities):
    """Test signing up multiple students for the same activity"""
    # Sign up first student
    response1 = client.post(
        "/activities/Art Club/signup?email=student1@mergington.edu"
    )
    assert response1.status_code == 200
    
    # Sign up second student
    response2 = client.post(
        "/activities/Art Club/signup?email=student2@mergington.edu"
    )
    assert response2.status_code == 200
    
    # Verify both are registered
    activities_response = client.get("/activities")
    activities = activities_response.json()
    art_club = activities["Art Club"]
    assert "student1@mergington.edu" in art_club["participants"]
    assert "student2@mergington.edu" in art_club["participants"]
    assert len(art_club["participants"]) == 3  # Original + 2 new


def test_availability_calculation(client, reset_activities):
    """Test that availability is correctly calculated"""
    response = client.get("/activities")
    data = response.json()
    
    # Programming Class has max 20, and 2 registered
    programming = data["Programming Class"]
    spots_left = programming["max_participants"] - len(programming["participants"])
    assert spots_left == 18
