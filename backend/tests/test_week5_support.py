from pathlib import Path


def test_search_movies(client, auth_headers):
    client.post(
        "/api/movies",
        headers=auth_headers,
        json={"title": "Jeju Wind", "description": "A sea trip", "location": "Jeju", "tags": ["travel"]},
    )
    client.post("/api/movies", headers=auth_headers, json={"title": "School Day"})

    response = client.get("/api/movies/search?q=jeju", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["total"] == 1
    assert body["data"]["items"][0]["title"] == "Jeju Wind"


def test_movie_resume_returns_latest_view(client, auth_headers):
    created = client.post("/api/movies", headers=auth_headers, json={"title": "Resume Movie"})
    movie_id = created.json()["data"]["id"]
    client.post(f"/api/movies/{movie_id}/view", headers=auth_headers, json={"watched_seconds": 10})
    client.post(f"/api/movies/{movie_id}/view", headers=auth_headers, json={"watched_seconds": 77, "completed": True})

    response = client.get(f"/api/movies/{movie_id}/resume", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["watched_seconds"] == 77
    assert body["data"]["completed"] is True


def test_family_feedback_timeline(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Timeline Movie"})
    movie_id = movie.json()["data"]["id"]
    client.post(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers, json={"content": "Warm memory"})

    response = client.get("/api/feedbacks/family", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["total"] == 1
    assert body["data"]["items"][0]["movie"]["title"] == "Timeline Movie"
    assert body["data"]["items"][0]["content"] == "Warm memory"


def test_stream_movie_supports_range(client, auth_headers):
    upload_dir = Path("uploads/family_1")
    upload_dir.mkdir(parents=True, exist_ok=True)
    video_path = upload_dir / "stream-test.mp4"
    video_path.write_bytes(b"0123456789")
    created = client.post(
        "/api/movies",
        headers=auth_headers,
        json={"title": "Stream Movie", "video_url": "http://localhost:8000/uploads/family_1/stream-test.mp4"},
    )
    movie_id = created.json()["data"]["id"]

    response = client.get(f"/api/movies/{movie_id}/stream", headers={**auth_headers, "Range": "bytes=2-5"})

    assert response.status_code == 206
    assert response.headers["content-range"] == "bytes 2-5/10"
    assert response.content == b"2345"

    token = auth_headers["Authorization"].split(" ", 1)[1]
    query_token_response = client.get(f"/api/movies/{movie_id}/stream?token={token}")

    assert query_token_response.status_code == 200
    assert query_token_response.content == b"0123456789"

    unauthorized = client.get(f"/api/movies/{movie_id}/stream")
    assert unauthorized.status_code == 401
