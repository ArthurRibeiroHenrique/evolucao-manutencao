import pytest

from api import SUPPORTED_VERSIONS, create_app


@pytest.fixture(params=SUPPORTED_VERSIONS)
def version(request):
    return request.param


@pytest.fixture
def client(version):
    app = create_app(version)
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def test_create_app_rejects_unknown_version():
    with pytest.raises(ValueError, match="Unsupported API version"):
        create_app("v3")


def test_health(client, version):
    response = client.get("/")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "service": "flask-api",
        "version": version,
    }


def test_version_info(client, version):
    response = client.get(f"/api/{version}")

    assert response.status_code == 200
    assert response.get_json()["version"] == version


def test_list_items(client, version):
    response = client.get(f"/api/{version}/items")
    body = response.get_json()

    assert response.status_code == 200
    assert body["version"] == version
    assert [item["id"] for item in body["items"]] == [1, 2]

    has_description = version != "v1"
    assert all(("description" in item) is has_description for item in body["items"])


def test_create_item(client, version):
    response = client.post(f"/api/{version}/items", json={"name": "New item"})
    item = response.get_json()["item"]

    assert response.status_code == 201
    assert item["name"] == "New item"


def test_create_item_requires_name(client, version):
    for payload in ({}, {"name": ""}, {"name": 42}):
        response = client.post(f"/api/{version}/items", json=payload)

        assert response.status_code == 400
        assert "name" in response.get_json()["error"]


def test_v2_create_item_keeps_description():
    with create_app("v2").test_client() as client:
        response = client.post(
            "/api/v2/items", json={"name": "New item", "description": "Details"}
        )

    assert response.get_json()["item"]["description"] == "Details"


def test_trailing_slash_is_accepted(client, version):
    assert client.get(f"/api/{version}/items/").status_code == 200


def test_unknown_route_returns_json_404(client, version):
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.get_json()["version"] == version


def test_method_not_allowed_returns_json_405(client, version):
    response = client.delete(f"/api/{version}/items")

    assert response.status_code == 405
    assert response.get_json()["version"] == version
