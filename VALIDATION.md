# Validation

- 242 unit tests passed; 36 live tests deselected. Sample-domain DNS and browser launch are mocked for unit tests; private-IP validation remains active.
- Render tests cover the public playground, readiness (200/503), optional API-key protection, Swagger key configuration, and authenticated API calls.
- Playground JavaScript syntax checked with Node.js.
- jsdom interaction checks passed: endpoint tabs and keyboard controls, API-key/proxy forwarding, redaction in copyable examples, JSON and literal HTML rendering, error status, binary download, large-response truncation, timeout, clipboard success/failure and HTTP(S) validation. These simulate responses and do not establish visual rendering or actual Cloudflare clearance.
- No Docker daemon is available here, so the production Brave Docker image has not been built locally.
- A local live-browser attempt could not start: the environment contains a Chromium wrapper but its browser binary is missing. Visual browser testing and real challenge verification remain unverified.
- No Render service has been created or deployed. Test the Docker build and live behavior after deploying to your Render account.

Legacy integration: 4 additional tests cover opt-in headers, unchanged default behavior, CORS visibility, and the cookie-header size bound. Dockerfile.headed is unbuilt here.
