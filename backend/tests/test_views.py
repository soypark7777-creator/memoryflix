def test_record_movie_view(client, auth_headers):
    created = client.post("/api/movies", headers=auth_headers, json={"title": "View Me"})
    movie_id = created.json()["data"]["id"]

    response = client.post(
        f"/api/movies/{movie_id}/view",
        headers=auth_headers,
        json={"watched_seconds": 42, "completed": False},
    )

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["movie_id"] == movie_id
    assert body["data"]["watched_seconds"] == 42
