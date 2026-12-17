from app.models import UserRole

API = "/api/v1/admin/providers"


def test_only_admins_can_see_providers(client, make_user, make_provider):
    make_provider("brian")
    assert client.get(API, headers=make_user("amina")).status_code == 403
    res = client.get(API, headers=make_user("boss", UserRole.admin))
    assert [p["business_name"] for p in res.json()] == ["Brian Works"]
