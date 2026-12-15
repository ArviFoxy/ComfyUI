# Local editor

This branch builds its own editor from ComfyUI_frontend v1.61.13. The Python
server uses web_local by default and fails if the bundle is missing. The
stock frontend wheel remains for upstream package metadata.

Install the Python requirements, Git and Node.js 24 with npm. From this
directory run these commands with your virtual environment active.

    python tools/build_local_editor.py
    python main.py --listen 127.0.0.1 --disable-all-custom-nodes --disable-product-tips

Setup downloads the pinned source and build dependencies. The build applies
tools/local-editor.patch to the exact source revision, checks the diff,
and uses the upstream frozen lockfile. Move local_editor_source aside before
changing the patch. Keep the server on loopback.

The backend omits the Comfy provider proxy, cloud deployment, manager startup,
remote editor installation and the URL checkpoint downloader. The editor
starts signed out with local configuration, a local queue and an empty graph.
It skips hosted telemetry initialization, account credentials, registry
requests, update checks and model download probes.

The build replaces vendor web destinations in served browser assets with
reserved .invalid addresses, including documentation links. The upstream
source checkout is build input and is never served. The browser's same-origin
policy remains enabled even when a provider key is configured.

## Provider nodes

Open Gemini > Configure Gemini API key or search for that command in the
command palette. Apply sets a session key in the local Python process.
Disable clears it and suppresses any environment key until restart.
Alternatively provide GEMINI_API_KEY in the server environment. The UI
never reads back the key. No credential goes into a workflow or setting.
All local clients share the server's key and can incur charges. Keep the
server on loopback and use trusted workflows. Launch with --offline to
disable these direct requests and the session key dialog.

Gemini text, raster image (including Nano Banana 3), and speech nodes send
inline inputs directly to Google's generateContent API when executed.
Availability and cost depend on the selected model and Google account.
No Comfy login, proxy upload, hosted price lookup or fallback is used.
The other provider schemas remain available for loading graphs. Unsupported
operations including Gemini video, decisions and SVG raise NotImplementedError.
Local input helpers continue to run.

## Checks

With Chrome installed, check a fresh editor session from another terminal.

    node tools/check_local_editor.cjs 8188

The test intercepts browser requests and sockets and checks CSP violations
and page errors during startup. Some upstream components still include
external links and dormant SDK code. The browser policy restricts page
requests, but cannot confine top-level navigation or standalone processes.
This fork does not sandbox Python, custom nodes or native dependencies.
Use the calling application's runtime restrictions as well.
