"""Exercise the provider boundary without network access or paid generations."""
from unittest.mock import MagicMock, patch

import pytest
import torch
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from comfy_api_nodes import google_client
from comfy_api_nodes.nodes_bfl import FluxProUltraImageNode
from comfy_api_nodes.nodes_gemini import GeminiNanoBanana3, GeminiVideoOmni


@pytest.mark.asyncio
async def test_session_key_is_write_only_and_same_origin():
    provider = google_client.GeminiProvider()
    app = web.Application()
    app.router.add_post("/key", provider.configure)
    async with TestClient(TestServer(app)) as client:
        assert (await client.post("/key", json={"key": "example"})).status == 403
        headers = {"Origin": str(client.make_url("/").origin())}
        assert (await client.post("/key", headers=headers, json={"key": "example"})).status == 204
        assert provider.session_key == "example"
        assert (await client.get("/key")).status == 405
        assert (await client.post("/key", headers=headers, json={"key": ""})).status == 204
        assert provider.session_key == ""


@pytest.mark.asyncio
async def test_no_provider_fallback(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(google_client.args, "offline", False)
    provider = google_client.GeminiProvider()
    with patch("aiohttp.ClientSession") as client:
        for node in (FluxProUltraImageNode, GeminiVideoOmni):
            with pytest.raises(NotImplementedError):
                node.execute()
        with pytest.raises(RuntimeError, match="Configure"):
            await provider.generate("gemini-nano-banana-3", None)
        monkeypatch.setenv("GEMINI_API_KEY", "example")
        with pytest.raises(ValueError):
            await provider.generate("gemini-test/other", None)
        monkeypatch.setattr(google_client.args, "offline", True)
        with pytest.raises(RuntimeError, match="offline"):
            await provider.generate("gemini-nano-banana-3", None)
        client.assert_not_called()


@pytest.mark.asyncio
async def test_nano_banana_inline_references(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "unused-env")
    monkeypatch.setattr(google_client.args, "offline", False)
    monkeypatch.setattr(google_client.provider, "session_key", "session-example")
    image = torch.zeros((1, 16, 16, 3))
    with patch("aiohttp.ClientSession") as client:
        session = client.return_value.__aenter__.return_value
        session.post = MagicMock()
        response = session.post.return_value.__aenter__.return_value
        response.status = 200

        async def result():
            parts = session.post.call_args.kwargs["json"]["contents"][0]["parts"]
            assert len(parts) == 6
            assert parts[1]["inlineData"] != parts[2]["inlineData"]
            return {"candidates": [{"content": {"role": "model", "parts": [parts[1]]}}]}

        response.json.side_effect = result
        output = await GeminiNanoBanana3.execute(
            prompt="test", resolution={"resolution": "1K", "aspect_ratio": "1:1"},
            background="transparent", thinking_level="MEDIUM", images={str(i): image + i / 5 for i in range(5)},
            seed=42, response_modalities="IMAGE",
        )
        assert len(output.result[0]) == 1
        session.post.assert_called_once()
        args, kwargs = session.post.call_args
        assert args[0] == "https://generativelanguage.googleapis.com/v1beta/models/gemini-nano-banana-3:generateContent"
        assert kwargs["headers"]["x-goog-api-key"] == "session-example"
        assert not kwargs["allow_redirects"]
        assert "session-example" not in str(kwargs["json"])
        assert "uploadImagesToStorage" not in kwargs["json"]
        assert kwargs["json"]["generationConfig"]["imageConfig"] == {
            "imageSize": "1K", "aspectRatio": "1:1", "background": "TRANSPARENT",
        }


@pytest.mark.asyncio
async def test_google_rejection_excludes_echoed_content():
    from unittest.mock import AsyncMock

    response = MagicMock(status=400)
    response.json = AsyncMock(return_value={"error": {
        "status": "INVALID_ARGUMENT", "message": 'Unknown name "imageOutputOptions" secret private text',
    }})
    assert await google_client.rejection(response, "secret") == (
        "Google Gemini returned HTTP 400 (INVALID_ARGUMENT). Unsupported request field imageOutputOptions"
    )
    response.json.side_effect = ValueError()
    assert await google_client.rejection(response, "secret") == "Google Gemini returned HTTP 400"
