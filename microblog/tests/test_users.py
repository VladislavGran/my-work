#tests/test_users.py
import pytest

@pytest.mark.asyncio
async def test_create_user(async_client):
    response = await async_client.post("/api/users", json={"username": "vlad"})
    assert response.status_code == 200
    assert response.json()["result"] is True
    assert "user_id" in response.json()
