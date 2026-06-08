def test_upload_and_list_media(client, auth_headers):
    response = client.post(
        "/api/media/upload",
        headers=auth_headers,
        files={"file": ("memory.jpg", b"not-a-real-image-but-ok", "image/jpeg")},
    )

    body = response.json()
    assert response.status_code == 201
    assert body["data"]["file_type"] == "photo"
    assert body["data"]["url"].startswith("http://localhost:8000/uploads/family_")

    library = client.get("/api/media/library", headers=auth_headers)
    assert library.status_code == 200
    assert library.json()["data"]["total"] == 1
    assert library.json()["data"]["summary"]["photo_count"] == 1
    assert library.json()["data"]["summary"]["total_size_bytes"] > 0


def test_upload_audio_media(client, auth_headers):
    response = client.post(
        "/api/media/upload",
        headers=auth_headers,
        files={"file": ("memory-song.mp3", b"fake-mp3", "audio/mpeg")},
    )

    body = response.json()
    assert response.status_code == 201
    assert body["data"]["file_type"] == "audio"
    assert body["data"]["url"].endswith("_memory-song.mp3")

    library = client.get("/api/media/library?file_type=audio", headers=auth_headers)
    assert library.status_code == 200
    assert library.json()["data"]["total"] == 1
    assert library.json()["data"]["summary"]["audio_count"] == 1


def test_chunk_upload_flow(client, auth_headers):
    init = client.post(
        "/api/media/upload/init",
        headers=auth_headers,
        json={
            "filename": "family-video.mp4",
            "content_type": "video/mp4",
            "total_size_bytes": 10,
            "total_chunks": 2,
        },
    )
    assert init.status_code == 201
    upload_id = init.json()["data"]["upload_id"]

    first = client.post(
        "/api/media/upload/chunk",
        headers=auth_headers,
        data={"upload_id": upload_id, "chunk_index": "0"},
        files={"chunk": ("chunk", b"01234", "application/octet-stream")},
    )
    second = client.post(
        "/api/media/upload/chunk",
        headers=auth_headers,
        data={"upload_id": upload_id, "chunk_index": "1"},
        files={"chunk": ("chunk", b"56789", "application/octet-stream")},
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["data"]["percent"] == 100

    complete = client.post("/api/media/upload/complete", headers=auth_headers, json={"upload_id": upload_id})

    body = complete.json()
    assert complete.status_code == 201
    assert body["data"]["file_type"] == "video"
    assert body["data"]["size_bytes"] == 10


def test_update_and_delete_media_file(client, auth_headers):
    uploaded = client.post(
        "/api/media/upload",
        headers=auth_headers,
        files={"file": ("editable.jpg", b"editable-image", "image/jpeg")},
    )
    media_id = uploaded.json()["data"]["id"]

    updated = client.patch(
        f"/api/media/{media_id}",
        headers=auth_headers,
        json={"taken_at": "2026-06-08T10:30:00", "gps_lat": 37.5, "gps_lon": 127.0},
    )

    assert updated.status_code == 200
    assert updated.json()["data"]["taken_at"].startswith("2026-06-08T10:30:00")
    assert updated.json()["data"]["gps_lat"] == 37.5
    assert updated.json()["data"]["gps_lon"] == 127.0

    deleted = client.delete(f"/api/media/{media_id}", headers=auth_headers)
    library = client.get("/api/media/library", headers=auth_headers)

    assert deleted.status_code == 204
    assert library.json()["data"]["total"] == 0


def test_cross_family_media_delete_forbidden(client, auth_headers):
    uploaded = client.post(
        "/api/media/upload",
        headers=auth_headers,
        files={"file": ("private.jpg", b"private-image", "image/jpeg")},
    )
    media_id = uploaded.json()["data"]["id"]
    other = client.post(
        "/api/families/create",
        json={
            "family_name": "Other Media Family",
            "admin_email": "other-media@example.com",
            "admin_password": "password123!",
            "admin_display_name": "Other",
            "admin_role": "admin",
        },
    )
    other_headers = {"Authorization": f"Bearer {other.json()['data']['access_token']}"}

    response = client.delete(f"/api/media/{media_id}", headers=other_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "NOT_YOUR_FAMILY"
