def test_like_toggle(client, auth_headers):
    created = client.post("/api/movies", headers=auth_headers, json={"title": "Like Me"})
    movie_id = created.json()["data"]["id"]

    first = client.post(f"/api/movies/{movie_id}/like", headers=auth_headers)
    second = client.post(f"/api/movies/{movie_id}/like", headers=auth_headers)

    assert first.status_code == 200
    assert first.json()["data"] == {"is_liked": True, "like_count": 1}
    assert second.status_code == 200
    assert second.json()["data"] == {"is_liked": False, "like_count": 0}
