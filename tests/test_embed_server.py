import pytest
from httpx import AsyncClient, ASGITransport

# from embed_server import app
from embed_server import app  # <-- safest and explicit


@pytest.mark.asyncio
async def test_ping():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/ping")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_count_tokens():
    payload = {"text": "This is a test sentence."}
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/count_tokens", json=payload)
    data = response.json()
    assert response.status_code == 200
    assert "tokens" in data
    assert isinstance(data["tokens"], int)
    assert data["tokens"] > 0


@pytest.mark.asyncio
async def test_embed_without_id():
    payload = {"text": "Embedding this without storing in Chroma"}
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/embed", json=payload)
    data = response.json()
    assert response.status_code == 200
    assert "embedding" in data
    assert isinstance(data["embedding"], list)
    assert all(isinstance(v, float) for v in data["embedding"])


@pytest.mark.asyncio
async def test_embed_with_id_and_metadata():
    payload = {
        "text": "Embedding this with Chroma storage",
        "id": "test_id_123",
        "metadata": {"source": "test_case", "note": "unit test"},
    }
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/embed", json=payload)
    data = response.json()
    assert response.status_code == 200
    assert "embedding" in data
    assert isinstance(data["embedding"], list)


@pytest.mark.asyncio
async def test_stats():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/stats")
    data = response.json()
    assert response.status_code == 200
    assert "collection" in data
    assert "documents" in data
    assert isinstance(data["documents"], int)
