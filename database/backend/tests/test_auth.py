"""Authentication and user profile tests."""

from __future__ import annotations


def test_register_login_profile_and_password_flow(client):
    # 1. Register
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test Candidate",
            "email": "candidate@example.com",
            "password": "StrongPassword123!",
            "target_role": "Python Developer",
            "experience_level": "Student / Fresher",
        },
    )
    assert reg_res.status_code == 201, reg_res.text
    reg_data = reg_res.json()
    assert "access_token" in reg_data
    assert reg_data["user"]["email"] == "candidate@example.com"

    # 2. Duplicate registration should return 409
    dup_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Duplicate",
            "email": "candidate@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert dup_res.status_code == 409

    # 3. Protected endpoint without token must fail with 401
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # 4. Login with valid credentials
    login_res = client.post(
        "/api/auth/login",
        json={"email": "candidate@example.com", "password": "StrongPassword123!"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 5. Bad password rejected
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "candidate@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # 6. Profile update
    prof_res = client.put(
        "/api/auth/profile",
        headers=headers,
        json={"headline": "CS Senior", "location": "Hyderabad, India"},
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["headline"] == "CS Senior"
    assert prof_res.json()["location"] == "Hyderabad, India"

    # 7. Password change + re-login
    pw_res = client.put(
        "/api/auth/password",
        headers=headers,
        json={"current_password": "StrongPassword123!", "new_password": "NewStrongPassword456!"},
    )
    assert pw_res.status_code == 200

    relogin = client.post(
        "/api/auth/login",
        json={"email": "candidate@example.com", "password": "NewStrongPassword456!"},
    )
    assert relogin.status_code == 200
