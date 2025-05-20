#tests/test_follows.py
import pytest

@pytest.mark.asyncio
async def test_follow_unfollow(async_client):
    u1 = await async_client.post("/api/users", json={"username": "alice"})
    u2 = await async_client.post("/api/users", json={"username": "bob"})

    uid1, uid2 = u1.json()["user_id"], u2.json()["user_id"]
    headers = {"api-key": str(uid1)}

    follow = await async_client.post(f"/api/users/{uid2}/follow", headers=headers)
    assert follow.status_code == 200
    assert follow.json()["result"] is True

    unfollow = await async_client.delete(f"/api/users/{uid2}/unfollow", headers=headers)
    assert unfollow.status_code == 200
    assert unfollow.json()["result"] is True
