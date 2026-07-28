from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import (
    admin,
    ambulance,
    analytics,
    attachments,
    auth,
    esanjeevani,
    facilities,
    fhir,
    imports,
    notifications,
    patients,
    referrals,
)
from app.core.config import get_settings
from app.core.errors import install_error_handlers


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Digital Hospital Referral System", version=settings.app_version)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.allowed_origins.split(",")],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )
    install_error_handlers(app)

    @app.get("/health")
    async def health():
        return {"status": "ok", "version": settings.app_version, "timestamp": datetime.now(timezone.utc).isoformat()}

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(facilities.router, prefix="/api/v1")
    app.include_router(patients.router, prefix="/api/v1")
    app.include_router(referrals.router, prefix="/api/v1")
    app.include_router(attachments.router, prefix="/api/v1")
    app.include_router(ambulance.router, prefix="/api/v1")
    app.include_router(esanjeevani.router, prefix="/api/v1")
    app.include_router(imports.router, prefix="/api/v1")
    app.include_router(analytics.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")
    app.include_router(notifications.router, prefix="/api/v1")
    app.include_router(fhir.router)
    return app


app = create_app()

