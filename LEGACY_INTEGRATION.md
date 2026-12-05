# Legacy integration

Reviewed source: the supplied `CloudflareBypassForScraping-legacy.zip` (archive commit b148a629e366a45dd37a4a29de1d08ec9f87bd58). An unchanged reference archive is in `reference/`; the running application uses `cf_bypasser/`.

## What was integrated

| Legacy behavior | This package |
| --- | --- |
| `/cookies`: JSON cookies and user agent | Already supported by the current API |
| `/html`: HTML plus `cookies` and `user_agent` headers | Added optional legacy response headers; enable `CF_LEGACY_HTML_HEADERS=true` |
| Browser-visible response headers | CORS now exposes both legacy and current metadata headers |
| Non-headless browser inside a virtual display | Added optional `Dockerfile.headed`, using Xvfb with the current Brave browser |
| HTTP proxy argument | Current API already supports it; keeps the current proxy relay |
| Cloudflare iframe/shadow-root handling | Current implementation already contains this behavior and additional challenge checks |

Legacy response headers are off by default. When enabled, the `cookies` header contains JSON, and `user_agent` contains the browser user agent, matching the old server. More than 8 KB of cookie-header data returns a clear 502 error; use `/cookies` for larger results. The current response metadata remains present. API authentication also applies to requests returning these headers.

Example after enabling the setting:

```python
import json
import requests
r = requests.get(
    'https://YOUR-SERVICE.onrender.com/html',
    params={'url': 'https://example.com'},
    timeout=150,
)
r.raise_for_status()
print(json.loads(r.headers['cookies']))
print(r.headers['user_agent'])
print(r.text)
```

## Optional virtual display on Render

The default `Dockerfile` and `render.yaml` retain the headless setup.

To try the legacy-style display:

1. For a manual Docker Web Service, set Dockerfile Path to `./Dockerfile.headed`. Leave Docker Command blank.
2. Set `CF_HEADLESS=false`, `CF_BROWSERS=1`, `CF_BROWSER_NO_SANDBOX=true`. In particular, replace the earlier `CF_HEADLESS=true` value: Render environment values override image defaults.
3. If using a Blueprint, edit its `dockerfilePath` to `./Dockerfile.headed` and its `CF_HEADLESS` value to `false`, then redeploy.
4. Optionally set `CF_LEGACY_HTML_HEADERS=true` for old clients.
5. Keep `/healthz` as the health-check path. The image uses `PORT` from Render.

The virtual display is internal. It does not expose VNC or a remote desktop. It needs more memory than the headless profile; review resources and costs before choosing a paid plan. It does not guarantee challenge clearance. Neither Docker profile has been built in this execution environment.

## What the supplied report proves

The screenshot says **Successful HTML requests 6/6** and **HTML fetching success rate 100%**. It lists pages named Image CAPTCHA, reCAPTCHA and Turnstile. Fetching their HTML does not establish that their challenges were solved or a valid token was produced. The supplied legacy code contains Cloudflare checkbox navigation, but no image-recognition solver or dedicated reCAPTCHA v2/v3 solver. These are not advertised as supported features.

The approved black and neon-lime UI is now implemented. It includes endpoint tabs, advanced settings, response metrics, downloads and copy buttons. Krishna and Work channel links remain in the working page.

Original upstream LICENSE is retained. No fixed Chrome 126 installer, VNC desktop, Manifest V2 proxy extension, or weak legacy URL check was imported into the active server; their original sources remain in the reference archive.
