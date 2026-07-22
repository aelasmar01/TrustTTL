from fastapi import FastAPI

from trustttl.config import get_settings
from trustttl.infrastructure.providers import FakeDatabaseProvider
from trustttl.logging import configure_logging

settings = get_settings()
configure_logging(settings)

app = FastAPI(
    title="TrustTTL API",
    description="Human-governed lifecycle management for SOC alert tuning.",
    version="0.0.1",
)


@app.get("/health", tags=["system"])
def health() -> dict[str, object]:
    database = FakeDatabaseProvider()
    return {
        "status": "ok",
        "app_env": settings.app_env,
        "demo_mode": settings.demo_mode,
        "providers": {
            "database": "fake",
            "database_reachable": database.healthcheck(),
            "embeddings": "fake",
            "evidence_storage": "fake",
            "notifications": "fake",
        },
    }

