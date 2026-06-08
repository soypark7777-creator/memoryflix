def create_movie(client, headers, title="Jeju Family Trip", category="travel"):
    return client.post(
        "/api/movies",
        headers=headers,
        json={
            "title": title,
            "description": "Warm trip memory",
            "poster_url": "https://example.com/poster.jpg",
            "video_url": "https://example.com/video.mp4",
            "duration_sec": 272,
            "event_date": "2025-10-15",
            "location": "Jeju",
            "category": category,
            "tags": ["travel", "family"],
            "people_ids": [1],
        },
    )


def test_create_get_patch_delete_movie(client, auth_headers):
    created = create_movie(client, auth_headers)
    body = created.json()
    movie_id = body["data"]["id"]

    assert created.status_code == 201
    assert body["data"]["title"] == "Jeju Family Trip"
    assert body["data"]["tags"] == ["travel", "family"]

    detail = client.get(f"/api/movies/{movie_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["data"]["stats"]["like_count"] == 0

    patched = client.patch(f"/api/movies/{movie_id}", headers=auth_headers, json={"title": "Updated Trip"})
    assert patched.status_code == 200
    assert patched.json()["data"]["title"] == "Updated Trip"

    deleted = client.delete(f"/api/movies/{movie_id}", headers=auth_headers)
    assert deleted.status_code == 204


def test_list_movies(client, auth_headers):
    first = create_movie(client, auth_headers, title="First Memory")
    create_movie(client, auth_headers, title="Second Memory")

    response = client.get("/api/movies?page=1&size=5", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["success"] is True
    assert body["data"]["total"] == 2
    assert body["data"]["items"][0]["id"] >= first.json()["data"]["id"]


def test_related_movies_use_category_people_and_tags(client, auth_headers):
    target = create_movie(client, auth_headers, title="Target Trip", category="travel")
    target_id = target.json()["data"]["id"]
    related = create_movie(client, auth_headers, title="Related Trip", category="travel")
    client.post("/api/movies", headers=auth_headers, json={"title": "Unrelated Cooking", "category": "cooking"})

    detail = client.get(f"/api/movies/{target_id}", headers=auth_headers)

    assert detail.status_code == 200
    related_titles = [movie["title"] for movie in detail.json()["data"]["related_movies"]]
    assert related.json()["data"]["title"] in related_titles
    assert "Unrelated Cooking" not in related_titles
