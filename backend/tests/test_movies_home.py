def test_home_returns_nine_sections(client, auth_headers):
    client.post(
        "/api/movies",
        headers=auth_headers,
        json={"title": "Travel Memory", "category": "travel", "tags": ["travel"]},
    )

    response = client.get("/api/movies/home", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["success"] is True
    assert len(body["data"]["sections"]) == 9
    assert any(section["key"] == "travel" and len(section["movies"]) == 1 for section in body["data"]["sections"])
