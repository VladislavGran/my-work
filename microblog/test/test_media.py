#test/test_media.py
import pytest
import os
from unittest.mock import patch
from pathlib import Path
import uuid
import io

@pytest.mark.asyncio
async def test_upload_media(async_client, tmp_path):
    # Создаем пользователя с уникальными данными
    unique_username = f"testuser_{uuid.uuid4().hex[:8]}"
    unique_api_key = f"testkey_{uuid.uuid4().hex[:8]}"
    user_response = await async_client.post(
        "/api/users",
        json={"username": unique_username, "api_key": unique_api_key}
    )
    assert user_response.status_code == 200, f"Failed to create user: {user_response.text}"
    user_id = user_response.json()["id"]

    # Создаем временную директорию для медиа
    media_dir = tmp_path / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    # Создаем временный файл
    file_path = tmp_path / "testfile.txt"
    file_path.write_bytes(b"Test content")

    # Патчим os.makedirs и builtins.open
    original_media_path = "static/media"
    test_media_path = str(media_dir)

    # Сохраняем оригинальную функцию os.makedirs
    original_makedirs = os.makedirs

    def mocked_makedirs(path, exist_ok=False):
        if path == original_media_path:
            path = test_media_path
        return original_makedirs(path, exist_ok=exist_ok)

    def mocked_open(file, *args, **kwargs):
        file = str(file)  # Преобразуем Path в строку
        if file.startswith(original_media_path):
            file = file.replace(original_media_path, test_media_path)
        return io.open(file, *args, **kwargs)

    with patch("os.makedirs", side_effect=mocked_makedirs), patch("builtins.open", side_effect=mocked_open):
        with open(file_path, "rb") as f:
            response = await async_client.post(
                "/api/medias",
                files={"file": ("testfile.txt", f, "text/plain")},
                headers={"api-key": unique_api_key}
            )

        assert response.status_code == 200, f"Failed to upload media: {response.text}"
        data = response.json()
        assert data["result"] is True
        assert "media_id" in data

        # Проверяем, что файл сохранён в тестовой директории
        saved_file = media_dir / f"{user_id}_testfile.txt"
        assert saved_file.exists(), f"Saved file {saved_file} does not exist"
        with open(saved_file, "rb") as f:
            assert f.read() == b"Test content"