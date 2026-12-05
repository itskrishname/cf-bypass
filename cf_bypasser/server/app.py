import hmac
import logging
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from fastapi import Security

from cf_bypasser.utils.constants import APP_VERSION
from cf_bypasser.utils.security import AccessLogRedactor
from .routes import setup_routes, lifespan


def create_app() -> FastAPI:
    auth_token = os.environ.get("CF_AUTH_TOKEN", "")
    app = FastAPI(
        title="Cloudflare Bypasser",
        description="DrissionPage-based Cloudflare bypasser with request mirroring",
        version=APP_VERSION,
        lifespan=lifespan,
        dependencies=[Security(APIKeyHeader(name="x-auth-token", auto_error=False))] if auth_token else [],
    )

    if auth_token:
        expected = auth_token.encode()

        @app.middleware("http")
        async def require_auth_token(request: Request, call_next):
            # These exact routes serve only local UI, schema, or readiness.
            if request.url.path in {"/playground", "/healthz", "/docs", "/docs/oauth2-redirect", "/redoc", "/openapi.json"}:
                return await call_next(request)
            if request.url.path == "/" and "x-hostname" not in request.headers:
                return await call_next(request)
            given = request.headers.get("x-auth-token", "").encode()
            if not hmac.compare_digest(given, expected):
                return JSONResponse(status_code=401, content={"detail": "Missing or invalid x-auth-token header"})
            return await call_next(request)

    # added after the auth middleware so it wraps it: CORS preflights are answered without a token
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["cookies", "user_agent", "x-cf-bypasser-cookies", "x-cf-bypasser-user-agent",
                        "x-cf-bypasser-final-url", "x-processing-time-ms"],
    )

    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s - %(name)s - %(message)s',
        datefmt='%H:%M:%S'
    )

    access_log = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, AccessLogRedactor) for f in access_log.filters):
        access_log.addFilter(AccessLogRedactor())

    @app.get("/playground", include_in_schema=False)
    async def playground():
        return FileResponse(Path(__file__).with_name("playground.html"), media_type="text/html")

    @app.get("/healthz", include_in_schema=False)
    async def health():
        from . import routes
        bypasser = routes.global_bypasser
        if bypasser is None:
            return JSONResponse(status_code=503, content={"status": "starting"})
        stats = bypasser.pool.stats()
        ready = stats["available"] + stats["busy"] > 0
        return JSONResponse(status_code=200 if ready else 503,
                            content={"status": "ok" if ready else "unavailable"})

    setup_routes(app)
    return app
