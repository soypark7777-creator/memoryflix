def test_cross_family_movie_access_is_forbidden(client):
    family_a = client.post(
        "/api/families/create",
        json={
            "family_name": "Family A",
            "admin_email": "a@test.com",
            "admin_password": "password123!",
            "admin_display_name": "A",
            "admin_role": "owner",
        },
    )
    headers_a = {"Authorization": f"Bearer {family_a.json()['data']['access_token']}"}
    movie_id = client.post("/api/movies", headers=headers_a, json={"title": "Private Movie"}).json()["data"]["id"]

    family_b = client.post(
        "/api/families/create",
        json={
            "family_name": "Family B",
            "admin_email": "b@test.com",
            "admin_password": "password123!",
            "admin_display_name": "B",
            "admin_role": "owner",
        },
    )
    headers_b = {"Authorization": f"Bearer {family_b.json()['data']['access_token']}"}

    response = client.get(f"/api/movies/{movie_id}", headers=headers_b)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "NOT_YOUR_FAMILY"
