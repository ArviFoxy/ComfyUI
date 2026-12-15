"""Invalidate vendor service hosts in generated browser resources."""
import re
from pathlib import Path


HOST = re.compile(rb"(?i)\b(?:comfy(?:ui)?\.(?:org|com|cloud|run|net)|comfyregistry\.org|comfyworkflows\.com|comfyapi\.com)\b")


def invalidate(data):
    return HOST.sub(b"disabled.invalid", data)


def scrub_bundle(bundle: Path):
    for path in bundle.rglob("*"):
        if path.suffix not in {".css", ".html", ".js", ".json", ".map", ".mjs", ".svg", ".txt"}:
            continue
        data = path.read_bytes()
        updated = invalidate(data)
        if updated != data:
            path.write_bytes(updated)
        if HOST.search(updated):
            raise RuntimeError(f"External vendor host in {path.name}")
