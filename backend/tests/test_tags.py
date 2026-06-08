def test_list_tags(client, auth_headers):
    client.post("/api/movies", headers=auth_headers, json={"title": "Tagged", "tags": ["family", "travel"]})

    response = client.get("/api/tags", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert {item["name"] for item in body["data"]["items"]} == {"family", "travel"}
