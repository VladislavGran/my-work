#tests/test_like.py
import pytest

@pytest.mark.asyncio
async def test_like_unlike_post(async_client):
    # создать пользователя и твит
    user_resp = await async_client.post("/api/users", json={"username": "liker"})
    user_id = user_resp.json()["user_id"]
    headers = {"api-key": str(user_id)}

    tweet_resp = await async_client.post("/api/tweets", json={"tweet_data": "likeable tweet"}, headers=headers)
    tweet_id = tweet_resp.json()["tweet_id"]

    # лайк
    like = await async_client.post(f"/api/tweets/{tweet_id}/like", headers=headers)
    assert like.status_code == 200
    assert like.json()["result"] is True

    # дизлайк
    unlike = await async_client.delete(f"/api/tweets/{tweet_id}/unlike", headers=headers)
    assert unlike.status_code == 200
    assert unlike.json()["result"] is True
