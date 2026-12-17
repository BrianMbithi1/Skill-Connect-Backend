API = "/api/v1/favourites"


def test_save_a_provider(client, make_user, make_provider):
    _, juma = make_provider("juma")
    amina = make_user("amina")
    res = client.post(API, json={"provider_id": juma}, headers=amina)
    assert res.status_code == 201
    assert res.json()["provider"]["business_name"] == "Juma Works"
