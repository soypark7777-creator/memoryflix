def test_join_family_invalid_invite_code(client):
    response = client.post(
        "/api/families/join",
        json={
            "invite_code": "BAD-2026-CODE",
            "email": "new@test.com",
            "password": "password123!",
            "display_name": "New Member",
            "role": "son",
        },
    )

    body = response.json()
    assert response.status_code == 404
    assert body["success"] is False
    assert body["error"]["code"] == "INVALID_INVITE_CODE"
