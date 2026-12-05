# Render deployment / Hinglish guide

## Deploy

1. Is folder ke **andar ke saare files** apne GitHub repository ke root mein upload karo. `Dockerfile`, `server.py`, `render.yaml`, `cf_bypasser/` aur `tests/` root par hone chahiye. `tests/test-requirements.txt` Docker build mein copy hota hai, isliye tests folder delete mat karo.
2. Render Dashboard → New → Blueprint → apni repository connect karo. `render.yaml` detect hone ke baad configuration review karke deploy karo. Blueprint default Free plan use karta hai.
3. Manual alternative: New → Web Service → GitHub repository → Language/Runtime **Docker** → Dockerfile Path `./Dockerfile` → Health Check Path `/healthz`. Docker Command blank chhodo. Python build/start command mat lagao.
4. Manual deployment mein environment variables: `CF_BROWSERS=1`, `CF_HEADLESS=true`, `CF_BROWSER_NO_SANDBOX=true`, `CF_MAX_SESSIONS=8`, `CF_FETCH_MAX_BYTES=10485760`. `PORT` Render supply karega; server `0.0.0.0:$PORT` par listen karta hai.
5. Deploy Live hone par Render jo actual HTTPS URL dega, use kholo. Home page test playground par jayega. `/docs` par Swagger UI hai.

Is ZIP ko prepare aur local tests se verify kiya gaya hai. Actual Render deployment aur real Cloudflare challenge test user ke Render account par karna baaki hai. Docker build ke liye Brave apt repository aur Python package index tak network access chahiye.

## URLs

`https://YOUR-SERVICE.onrender.com` sirf example hai; apna actual Render URL use karo.

| Path | Kaam |
| --- | --- |
| `/` or `/playground` | Browser se API test; HTML text ke roop mein dikhta hai |
| `/docs` | Interactive API documentation / Try it out |
| `/healthz` | Public readiness probe; 503 if no browser is ready |
| `/cookies?url=...` | JSON cookies + user agent |
| `/html?url=...` | Raw HTML |
| `/fetch?url=...` | Resource bytes |
| `/browsers` | Browser pool status |

Original mirror aur Turnstile routes bhi available hain; `/docs` aur original README dekho. New UI/readiness paths ab local service ke liye reserved hain. Root request with `x-hostname` original mirror behavior rakhta hai.

## Public API / optional key

Default `CF_AUTH_TOKEN` set nahi hai: koi bhi API call kar sakta hai. Public access ka matlab unlimited capacity nahi hai: default ek browser hai aur requests queue ho sakti hain. Separate per-user keys, billing aur rate limits is project mein nahi hain.

Key chahiye to Render → Environment → `CF_AUTH_TOKEN` mein strong random value set karke redeploy karo. Playground mein key field aur Swagger mein **Authorize** use karo. Users ko `x-auth-token` header mein wahi key deni hogi. UI, docs, OpenAPI schema aur health route public rehte hain; actual API aur mirror routes protected hain. Key ko URL/query mein mat bhejo. No key ko restore karne ke liye variable remove karo.

### cURL

```bash
curl --get 'https://YOUR-SERVICE.onrender.com/cookies' \
  --data-urlencode 'url=https://example.com'
```

Key enabled ho to `-H 'x-auth-token: YOUR_API_KEY'` add karo.

### Python

```python
import requests

response = requests.get(
    'https://YOUR-SERVICE.onrender.com/cookies',
    params={'url': 'https://example.com'},
    # headers={'x-auth-token': 'YOUR_API_KEY'},  # only if enabled
    timeout=150,
)
response.raise_for_status()
print(response.json())
```

### JavaScript

```javascript
const api = new URL('https://YOUR-SERVICE.onrender.com/cookies');
api.searchParams.set('url', 'https://example.com');
const response = await fetch(api, {
  // headers: {'x-auth-token': 'YOUR_API_KEY'}, // only if enabled
});
if (!response.ok) throw new Error(await response.text());
console.log(await response.json());
```

## Memory, sleep aur limitations

- Free plan mein 512 MB RAM hai. Browser aur Python ko ek saath memory chahiye; Free par memory error ho sakta hai. `CF_BROWSERS=1` se start karo. Actual browser load ke liye 2 GB RAM plan consider karo; yeh performance guarantee nahi hai. Plan badalne se pehle Render par cost review karo. Blueprint default Free hai.
- Free service 15 minute inactivity par sleep hoti hai. Agla request wake-up mein lagbhag ek minute le sakta hai. Repeated memory/restart errors mein Render logs dekho.
- `/healthz` 503 ka matlab browser pool unavailable hai. Deploy logs mein Brave startup check karo.
- Headless Brave aur Render datacenter IP par kuch sites challenge reject kar sakti hain. Hosting successful hone se har site bypass hone ki guarantee nahi. Apni ya authorized sites par test karo.
- Clearance cookies IP aur user agent se tied ho sakte hain. Server ke cookies ko doosre IP par use karna fail ho sakta hai.
- Cache default off hai; Render local files restarts/redeploys par persist nahi karte.
- Public arbitrary-URL API mein resource usage aur access control ko apne use ke mutabik manage karo. Existing private-IP checks full browser network isolation nahi hain.

Official references:
- https://render.com/docs/docker
- https://render.com/docs/web-services
- https://render.com/docs/health-checks
- https://render.com/docs/free
- https://render.com/docs/compute-plans

## Legacy source integration

See `LEGACY_INTEGRATION.md` for the supplied legacy archive comparison. To enable old `/html` response headers, set `CF_LEGACY_HTML_HEADERS=true`. To try a browser in a virtual display, use `Dockerfile.headed` **and set `CF_HEADLESS=false` in Render**. The standard Blueprint retains headless mode by default.

## Approved website UI

The black/neon-lime Krishna API design is implemented in `cf_bypasser/server/playground.html`. It is self-contained (no remote fonts, scripts or UI CDN required). Mobile uses stacked request/response cards; desktop uses two columns. Cookies, HTML and Fetch tabs select the endpoint; Advanced settings contains the optional API key and proxy. Response cards show actual HTTP status, elapsed time and bytes only after a request. Copy/download buttons and the Telegram credits are wired. The default API behavior and optional legacy headers remain available.

The cURL example updates with the URL and selected endpoint, but substitutes placeholders for entered keys and proxy credentials. Clipboard copy requires browser permission; manual selection is available if copy fails.

For UI interaction checks with Node.js (separate from production Python dependencies):

```bash
cd tests/ui
npm install
npm test
```

Upload this updated package's files to the repository root and deploy via the included Blueprint, as described above. No live Render deployment has been performed here.
