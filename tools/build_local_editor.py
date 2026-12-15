"""Build the local browser bundle. Only this setup step needs network access."""
import os
from pathlib import Path
import shutil
import subprocess

from local_hosts import scrub_bundle

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "local_editor_source"
REVISION = "bbd4f88a9dd8e0f91d7b027d3f44b578b170e560"
PATCH = ROOT / "tools/local-editor.patch"


def build():
    env = dict(os.environ, CI="true", NODE_OPTIONS="--max-old-space-size=8192", npm_config_audit="false")

    def run(*args):
        subprocess.run(args, cwd=SOURCE, env=env, check=True)

    if not SOURCE.exists():
        subprocess.run(["git", "clone", "--depth", "1", "--branch", "v1.61.13",
                        "https://github.com/Comfy-Org/ComfyUI_frontend.git", SOURCE], check=True)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip() != REVISION:
        raise RuntimeError("Unexpected editor checkout. Move local_editor_source aside and retry.")
    if subprocess.run(["git", "diff", "--quiet", "HEAD"], cwd=SOURCE).returncode == 0:
        run("git", "apply", "--unidiff-zero", PATCH)
    diff = subprocess.check_output(["git", "diff", "--no-color", "-U0", "HEAD"], cwd=SOURCE)
    if diff.replace(b"\r\n", b"\n") != PATCH.read_bytes().replace(b"\r\n", b"\n"):
        raise RuntimeError("Unexpected editor changes. Move local_editor_source aside and retry.")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise RuntimeError("Install Node.js 24 with npm first.")
    run(npm, "exec", "--yes", "--package=pnpm@12.23.0", "--", "pnpm", "install",
        "--frozen-lockfile", "--ignore-scripts")
    run("node", "node_modules/vue-tsc/bin/vue-tsc.js", "-b", "tsconfig.packages.json")
    run("node", "node_modules/vite/bin/vite.js", "build", "--config", "vite.config.mts",
        "--outDir", "dist/local")
    scrub_bundle(SOURCE / "dist/local")
    shutil.copytree(SOURCE / "dist/local", ROOT / "web_local", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.map"))
    scrub_bundle(ROOT / "web_local")


if __name__ == "__main__":
    build()
