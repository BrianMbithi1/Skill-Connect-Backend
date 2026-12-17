API = "/api/v1/services"


def test_add_and_find_a_service(client, make_provider):
    headers, _ = make_provider("juma")
    res = client.post(API, json={"category_id": 2, "name": "Unclog drain", "price": 1500}, headers=headers)
    assert res.status_code == 201

    found = client.get(f"{API}?category=plumbing").json()
    assert [s["name"] for s in found] == ["Unclog drain"]
    assert found[0]["provider"]["business_name"] == "Juma Works"
