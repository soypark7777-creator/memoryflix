def test_list_members_and_update_me(client, auth_headers):
    list_response = client.get("/api/members", headers=auth_headers)

    assert list_response.status_code == 200
    assert list_response.json()["data"]["items"][0]["display_name"] == "Soyeon"

    update_response = client.patch(
        "/api/members/me",
        headers=auth_headers,
        json={"display_name": "Soyeon Updated", "large_text_mode": True},
    )

    body = update_response.json()
    assert update_response.status_code == 200
    assert body["data"]["display_name"] == "Soyeon Updated"
    assert body["data"]["large_text_mode"] is True


def test_get_my_stats(client, auth_headers):
    movie = client.post(
        "/api/movies",
        headers=auth_headers,
        json={"title": "Stats Trip", "category": "travel"},
    )
    movie_id = movie.json()["data"]["id"]
    client.post(f"/api/movies/{movie_id}/view", headers=auth_headers, json={"watched_seconds": 42})
    client.post(f"/api/movies/{movie_id}/like", headers=auth_headers)
    client.post(f"/api/movies/{movie_id}/feedbacks", headers=auth_headers, json={"content": "Loved it"})

    response = client.get("/api/members/me/stats", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["most_viewed_category"] == "travel"
    assert body["data"]["total_views"] == 1
    assert body["data"]["total_likes_given"] == 1
    assert body["data"]["total_feedbacks_written"] == 1
    assert body["data"]["last_viewed_movie"]["id"] == movie_id
