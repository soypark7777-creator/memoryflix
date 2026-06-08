from pathlib import Path


def test_upload_audio_webm(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Audio Feedback Movie"})
    movie_id = movie.json()["data"]["id"]

    response = client.post(
        f"/api/movies/{movie_id}/feedbacks/audio",
        headers=auth_headers,
        files={"audio": ("test.webm", b"WEBM", "audio/webm")},
    )

    body = response.json()
    assert response.status_code == 201
    assert body["data"]["audio_url"].startswith("/uploads/family_1/audio/")
    assert body["data"]["audio_url"].endswith(".webm")


def test_upload_standalone_audio(client, auth_headers):
    response = client.post(
        "/api/media/upload/audio",
        headers=auth_headers,
        files={"file": ("voice.mp3", b"MP3", "audio/mpeg")},
    )

    body = response.json()
    assert response.status_code == 201
    assert body["data"]["audio_url"].startswith("/uploads/family_1/audio/")
    assert body["data"]["audio_url"].endswith(".mp3")
    assert "duration_sec" in body["data"]


def test_upload_audio_invalid_format(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Invalid Audio Movie"})
    movie_id = movie.json()["data"]["id"]

    response = client.post(
        f"/api/movies/{movie_id}/feedbacks/audio",
        headers=auth_headers,
        files={"audio": ("test.exe", b"binary", "application/octet-stream")},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "UNSUPPORTED_AUDIO_FORMAT"


def test_upload_audio_too_large(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Large Audio Movie"})
    movie_id = movie.json()["data"]["id"]

    response = client.post(
        f"/api/movies/{movie_id}/feedbacks/audio",
        headers=auth_headers,
        files={"audio": ("big.webm", b"x" * (10 * 1024 * 1024 + 1), "audio/webm")},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "AUDIO_TOO_LARGE"


def test_upload_audio_wrong_family(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Private Audio Movie"})
    movie_id = movie.json()["data"]["id"]
    other = client.post(
        "/api/families/create",
        json={
            "family_name": "Other Family",
            "admin_email": "other-audio@example.com",
            "admin_password": "password123!",
            "admin_display_name": "Other",
            "admin_role": "admin",
        },
    )
    other_headers = {"Authorization": f"Bearer {other.json()['data']['access_token']}"}

    response = client.post(
        f"/api/movies/{movie_id}/feedbacks/audio",
        headers=other_headers,
        files={"audio": ("test.webm", b"WEBM", "audio/webm")},
    )

    assert response.status_code == 403


def test_audio_url_can_create_feedback(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Audio Feedback Save"})
    movie_id = movie.json()["data"]["id"]
    audio = client.post(
        f"/api/movies/{movie_id}/feedbacks/audio",
        headers=auth_headers,
        files={"audio": ("voice.ogg", b"OGG", "audio/ogg")},
    )
    audio_url = audio.json()["data"]["audio_url"]

    response = client.post(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers, json={"audio_url": audio_url})

    assert response.status_code == 201
    assert response.json()["data"]["audio_url"] == audio_url
    assert Path("uploads/family_1/audio").exists()
