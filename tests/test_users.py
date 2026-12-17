API = "/api/v1/users/me"


def test_update_my_account(client, make_user):
    res = client.patch(API, json={"full_name": "Brian Mutuku", "phone": "+254712345678"}, headers=make_user("brian"))
    assert res.status_code == 200
    assert res.json()["full_name"] == "Brian Mutuku"
