"""Direct Gemini provider for the optional node catalog."""
import os
import re

import aiohttp
from aiohttp import web

from comfy.cli_args import args
from comfy_api_nodes.apis.gemini import GeminiGenerateContentResponse


async def rejection(response, key):
    # Extract schema diagnostics only. Google may echo submitted content in messages.
    prefix = f"Google Gemini returned HTTP {response.status}"
    try:
        body = await response.json(content_type=None)
    except (ValueError, aiohttp.ClientError, TimeoutError):
        return prefix
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict):
        return prefix
    status = str(error.get("status", ""))
    if re.fullmatch(r"[A-Z_]{1,64}", status):
        prefix += f" ({status})"
    unknown = re.search(r'Unknown name "([a-zA-Z_][a-zA-Z_0-9]{0,63})"', str(error.get("message")))
    if unknown:
        prefix += f". Unsupported request field {unknown[1]}"
    return prefix.replace(key, "[redacted]")


class GeminiProvider:
    def __init__(self):
        self.session_key = None

    async def configure(self, request):
        if (request.remote not in {"127.0.0.1", "::1"}
                or request.url.host not in {"localhost", "127.0.0.1", "::1"}
                or request.headers.get("Origin") != str(request.url.origin())
                or request.content_type != "application/json"):
            raise web.HTTPForbidden()
        body = await request.json()
        key = body.get("key") if isinstance(body, dict) else None
        if not isinstance(key, str) or len(key) > 512 or (key and not re.fullmatch(r"[A-Za-z0-9_.-]+", key)):
            raise web.HTTPBadRequest(text="Invalid key format")
        self.session_key = key
        return web.Response(status=204, headers={"Cache-Control": "no-store"})

    async def generate(self, model, data):
        if args.offline:
            raise RuntimeError("Direct Gemini requests are disabled by --offline.")
        key = self.session_key if self.session_key is not None else os.environ.get("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("Configure a Gemini API key in the Gemini menu or set GEMINI_API_KEY.")
        if not re.fullmatch(r"gemini-[A-Za-z0-9._-]+", model):
            raise ValueError("Invalid Gemini model name.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = data.model_dump(mode="json", exclude_none=True)
        timeout = aiohttp.ClientTimeout(total=180, connect=10)
        try:
            async with aiohttp.ClientSession(timeout=timeout, trust_env=False) as session:
                async with session.post(url, headers={"x-goog-api-key": key}, json=payload,
                                        allow_redirects=False) as response:
                    if response.status != 200:
                        raise RuntimeError(await rejection(response, key))
                    result = await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError):
            raise RuntimeError("Gemini request failed. Check the job before retrying.") from None
        return GeminiGenerateContentResponse.model_validate(result)


provider = GeminiProvider()
generate_content = provider.generate
