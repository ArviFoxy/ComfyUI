"""The local editor always serves a same-origin browser policy."""

from unittest.mock import MagicMock

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

import server


async def pong(request):
    return web.Response(text="pong")


@pytest.mark.asyncio
async def test_csp_header():
    prompt_server = server.PromptServer(None, MagicMock(enabled=False))
    prompt_server.app.router.add_get("/ping", pong)
    async with TestClient(TestServer(prompt_server.app)) as client:
        resp = await client.get("/ping")
        assert resp.status == 200
        assert resp.headers["X-DNS-Prefetch-Control"] == "off"
        assert "form-action 'self'" in resp.headers["Content-Security-Policy"]
        assert "connect-src 'self' data:" in resp.headers["Content-Security-Policy"]
