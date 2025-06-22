import pytest
from datetime import UTC, datetime, timedelta

pytestmark = pytest.mark.anyio


async def test_create_short_url(client):
    response = await client.post(
        "/api/v1/links",
        json={"original_url": "https://example.com/articles/fastapi"},
    )

    body = response.json()

    assert response.status_code == 201
    assert body["original_url"] == "https://example.com/articles/fastapi"
    assert body["short_code"]
    assert body["short_url"].endswith(f"/{body['short_code']}")
    assert body["click_count"] == 0
    assert body["is_active"] is True


async def test_create_short_url_with_custom_alias(client):
    response = await client.post(
        "/api/v1/links",
        json={
            "original_url": "https://example.com/custom",
            "custom_alias": "blink-docs",
        },
    )

    assert response.status_code == 201
    assert response.json()["short_code"] == "blink-docs"


async def test_duplicate_alias_returns_conflict(client):
    payload = {
        "original_url": "https://example.com/one",
        "custom_alias": "team-link",
    }

    await client.post("/api/v1/links", json=payload)
    response = await client.post(
        "/api/v1/links",
        json={"original_url": "https://example.com/two", "custom_alias": "team-link"},
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "duplicate_alias"


async def test_redirect_existing_short_url_increments_click_count(client):
    create_response = await client.post(
        "/api/v1/links",
        json={"original_url": "https://example.com/redirect-me", "custom_alias": "jump"},
    )

    short_code = create_response.json()["short_code"]

    response = await client.get(f"/{short_code}", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "https://example.com/redirect-me"

    stats_response = await client.get(f"/api/v1/links/{short_code}/stats")
    assert stats_response.json()["click_count"] == 1


async def test_redirect_missing_short_url_returns_not_found(client):
    response = await client.get("/missing", follow_redirects=False)

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "link_not_found"


async def test_expired_link_returns_gone(client):
    expires_at = (datetime.now(UTC) + timedelta(minutes=5)).isoformat()
    await client.post(
        "/api/v1/links",
        json={
            "original_url": "https://example.com/expiring",
            "custom_alias": "old-link",
            "expires_at": expires_at,
        },
    )

    await client.delete("/api/v1/links/old-link")
    response = await client.get("/old-link", follow_redirects=False)

    assert response.status_code == 410
    assert response.json()["detail"]["code"] == "link_inactive"


async def test_create_with_past_expiration_is_rejected(client):
    response = await client.post(
        "/api/v1/links",
        json={
            "original_url": "https://example.com/expired-at-create",
            "expires_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat(),
        },
    )

    assert response.status_code == 422


async def test_deactivate_link(client):
    await client.post(
        "/api/v1/links",
        json={"original_url": "https://example.com/deactivate", "custom_alias": "sleep"},
    )

    delete_response = await client.delete("/api/v1/links/sleep")
    redirect_response = await client.get("/sleep", follow_redirects=False)

    assert delete_response.status_code == 204
    assert redirect_response.status_code == 410
    assert redirect_response.json()["detail"]["code"] == "link_inactive"


async def test_stats_endpoint(client):
    await client.post(
        "/api/v1/links",
        json={"original_url": "https://example.com/stats", "custom_alias": "metrics"},
    )
    await client.get("/metrics", follow_redirects=False)
    await client.get("/metrics", follow_redirects=False)

    response = await client.get("/api/v1/links/metrics/stats")

    body = response.json()

    assert response.status_code == 200
    assert body["short_code"] == "metrics"
    assert body["click_count"] == 2


async def test_expired_link_behavior(client, db_session):
    from app.models.short_url import ShortURL

    db_session.add(
        ShortURL(
            original_url="https://example.com/expired",
            short_code="expired-link",
            expires_at=datetime.now(UTC) - timedelta(minutes=1),
        )
    )
    db_session.commit()

    response = await client.get("/expired-link", follow_redirects=False)

    assert response.status_code == 410
    assert response.json()["detail"]["code"] == "link_expired"
