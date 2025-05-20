#tests/test_tweets.py
import pytest

@pytest.mark.asyncio
async def test_create_and_delete_tweet(async_client):
    # создаём пользователя
    user_resp = await async_client.post("/api/users", json={"username": "poster"})
    user_id = user_resp.json()["user_id"]
    headers = {"api-key": str(user_id)}

    # создаём твит
    tweet_payload = {"tweet_data": "Test tweet"}
    tweet_resp = await async_client.post("/api/tweets", json=tweet_payload, headers=headers)
    assert tweet_resp.status_code == 200
    tweet_id = tweet_resp.json()["tweet_id"]

    # удаляем твит
    del_resp = await async_client.delete(f"/api/tweets/{tweet_id}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json() == {"result": True}
