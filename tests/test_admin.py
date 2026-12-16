from app.models import UserRole


API = "/api/v1/admin"


def test_only_admin_can_list_providers(client, make_user, make_provider):
    customer = make_user("customer")
    provider, _ = make_provider("Brian")
    admin = make_user("admin", UserRole.admin)

    assert client.get(f"{API}/providers").status_code == 401
    assert client.get(f"{API}/providers", headers=customer).status_code == 403
    assert client.get(f"{API}/providers", headers=provider).status_code == 403

    response = client.get(f"{API}/providers", headers=admin)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["business_name"] == "Brian Works"


def test_admin_can_approve_provider(client, make_user, make_provider):
    admin = make_user("admin", UserRole.admin)
    _, provider_id = make_provider("brian")

    response = client.patch(
        f"{API}/providers/{provider_id}/verification",
        headers=admin,
        json={"is_verified": True},
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is True


def test_admin_can_reject_provider(client, make_user, make_provider):
    admin = make_user("admin", UserRole.admin)
    _, provider_id = make_provider("brian", verified=True)

    response = client.patch(
        f"{API}/providers/{provider_id}/verification",
        headers=admin,
        json={"is_verified": False},
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is False


def test_non_admin_cannot_verify_provider(client, make_user, make_provider):
    customer = make_user("customer")
    _, provider_id = make_provider("brian")

    response = client.patch(
        f"{API}/providers/{provider_id}/verification",
        headers=customer,
        json={"is_verified": True},
    )

    assert response.status_code == 403


def test_provider_not_found(client, make_user):
    admin = make_user("admin", UserRole.admin)

    response = client.patch(
        f"{API}/providers/999/verification",
        headers=admin,
        json={"is_verified": True},
    )

    assert response.status_code == 404


def test_make_admin_script(db, session_factory, monkeypatch, capsys):
    from app.models import User
    from scripts import make_admin as admin_script

    user = User(
        email="brian@test.ke",
        full_name="Brian",
        role=UserRole.customer,
    )
    db.add(user)
    db.commit()

    monkeypatch.setattr(admin_script, "SessionLocal", session_factory)

    assert admin_script.make_admin("BRIAN@test.ke") is True

    db.refresh(user)
    assert user.role == UserRole.admin
    assert "is now an admin" in capsys.readouterr().out


def test_make_admin_script_unknown_email(session_factory, monkeypatch, capsys):
    from scripts import make_admin as admin_script

    monkeypatch.setattr(admin_script, "SessionLocal", session_factory)

    assert admin_script.make_admin("missing@test.ke") is False
    assert "No account found" in capsys.readouterr().out