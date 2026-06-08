def test_create_family_success(client):
    response = client.post(
        "/api/families/create",
        json={
            "family_name": "Kim Family",
            "admin_email": "soyeon@test.com",
            "admin_password": "password123!",
            "admin_display_name": "Soyeon",
            "admin_role": "daughter",
        },
    )

    body = response.json()
    assert response.status_code == 201
    assert body["success"] is True
    assert body["data"]["family"]["invite_code"]
    assert body["data"]["member"]["is_admin"] is True
    assert body["data"]["access_token"]
    assert body["data"]["refresh_token"]


def test_create_family_email_duplicate(client):
    payload = {
        "family_name": "Kim Family",
        "admin_email": "dupe@test.com",
        "admin_password": "password123!",
        "admin_display_name": "Soyeon",
        "admin_role": "daughter",
    }
    client.post("/api/families/create", json=payload)
    response = client.post("/api/families/create", json=payload)

    body = response.json()
    assert response.status_code == 409
    assert body["success"] is False
    assert body["error"]["code"] == "EMAIL_ALREADY_EXISTS"


def test_login_success(client):
    client.post(
        "/api/families/create",
        json={
            "family_name": "Kim Family",
            "admin_email": "login@test.com",
            "admin_password": "password123!",
            "admin_display_name": "Soyeon",
            "admin_role": "daughter",
        },
    )

    response = client.post("/api/auth/login", json={"email": "login@test.com", "password": "password123!"})

    body = response.json()
    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"]["member"]["display_name"] == "Soyeon"
    assert body["data"]["access_token"]


def test_login_invalid_credentials(client):
    response = client.post("/api/auth/login", json={"email": "missing@test.com", "password": "bad-password"})

    body = response.json()
    assert response.status_code == 401
    assert body["success"] is False
    assert body["error"]["code"] == "INVALID_CREDENTIALS"


def test_get_me_with_token(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"]["member"]["email"] == "admin@example.com"
    assert body["data"]["family"]["family_name"] == "Kim Family"


def test_get_members_me_alias_with_token(client, auth_headers):
    response = client.get("/api/members/me", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"]["member"]["email"] == "admin@example.com"
    assert body["data"]["family"]["family_name"] == "Kim Family"


def test_get_me_without_token(client):
    response = client.get("/api/auth/me")

    body = response.json()
    assert response.status_code == 401
    assert body["success"] is False
    assert body["error"]["code"] == "TOKEN_INVALID"


def test_join_family_sets_large_text_mode(client):
    created = client.post(
        "/api/families/create",
        json={
            "family_name": "Kim Family",
            "admin_email": "owner@test.com",
            "admin_password": "password123!",
            "admin_display_name": "Owner",
            "admin_role": "daughter",
        },
    )
    invite_code = created.json()["data"]["family"]["invite_code"]

    response = client.post(
        "/api/families/join",
        json={
            "invite_code": invite_code,
            "email": "grandma@test.com",
            "password": "password123!",
            "display_name": "Grandma",
            "role": "grandmother",
            "birth_year": 1948,
        },
    )

    body = response.json()
    assert response.status_code == 201
    assert body["success"] is True
    assert body["data"]["member"]["large_text_mode"] is True
