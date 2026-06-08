def test_create_list_delete_feedback(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Feedback Movie"})
    movie_id = movie.json()["data"]["id"]

    created = client.post(
        f"/api/movies/{movie_id}/feedbacks",
        headers=auth_headers,
        json={"content": "This memory feels warm.", "audio_url": None},
    )

    assert created.status_code == 201
    feedback_id = created.json()["data"]["id"]
    assert created.json()["data"]["member"]["display_name"] == "Soyeon"

    listed = client.get(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers)
    assert listed.status_code == 200
    assert len(listed.json()["data"]["items"]) == 1

    deleted = client.delete(f"/api/feedbacks/{feedback_id}", headers=auth_headers)
    assert deleted.status_code == 204

    listed_again = client.get(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers)
    assert listed_again.json()["data"]["items"] == []


def test_create_empty_feedback_rejected(client, auth_headers):
    movie = client.post("/api/movies", headers=auth_headers, json={"title": "Empty Feedback Movie"})
    movie_id = movie.json()["data"]["id"]

    response = client.post(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers, json={"content": "   "})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "EMPTY_CONTENT"


def test_cross_family_feedback_access_is_forbidden(client):
    family_a = client.post(
        "/api/families/create",
        json={
            "family_name": "Family A",
            "admin_email": "feedback-a@test.com",
            "admin_password": "password123!",
            "admin_display_name": "A",
            "admin_role": "owner",
        },
    )
    headers_a = {"Authorization": f"Bearer {family_a.json()['data']['access_token']}"}
    movie_id = client.post("/api/movies", headers=headers_a, json={"title": "Private Feedback Movie"}).json()["data"]["id"]

    family_b = client.post(
        "/api/families/create",
        json={
            "family_name": "Family B",
            "admin_email": "feedback-b@test.com",
            "admin_password": "password123!",
            "admin_display_name": "B",
            "admin_role": "owner",
        },
    )
    headers_b = {"Authorization": f"Bearer {family_b.json()['data']['access_token']}"}

    response = client.get(f"/api/movies/{movie_id}/feedbacks", headers=headers_b)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "NOT_YOUR_FAMILY"
