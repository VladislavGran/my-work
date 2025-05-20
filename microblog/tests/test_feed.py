#tests/test_feed.py
import pytest

@pytest.mark.asyncio
async def test_feed_sorted_by_likes(async_client):
    # создаём двух пользователей
    user1 = await async_client.post("/api/users", json={"username": "reader"})
    user2 = await async_client.post("/api/users", json={"username": "author"})

    uid1, uid2 = user1.json()["user_id"], user2.json()["user_id"]
    h1, h2 = {"api-key": str(uid1)}, {"api-key": str(uid2)}

    # подписываем reader на author
    await async_client.post(f"/api/users/{uid2}/follow", headers=h1)

    # author публикует 2 твита
    t1 = await async_client.post("/api/tweets", json={"tweet_data": "tweet one"}, headers=h2)
    t2 = await async_client.post("/api/tweets", json={"tweet_data": "tweet two"}, headers=h2)
    id1, id2 = t1.json()["tweet_id"], t2.json()["tweet_id"]

    # ставим лайк на второй
    await async_client.post(f"/api/tweets/{id2}/like", headers=h1)

    # читаем ленту
    feed = await async_client.get("/api/feed", headers=h1)
    tweets = feed.json()["feed"]

    assert tweets[0]["id"] == id2  # tweet with like comes first
    assert tweets[1]["id"] == id1
