import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.database.session import Base, engine
from app.models import *  # noqa: F401,F403  (ensures all models are registered)

from app.api.routes import auth, chat, services, compliance, documents, dashboard
from app.api.routes.notifications import router as notifications_router, profile_router
from app.api.routes.admin import health_router, rag_router, analytics_router

settings = get_settings()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sevasathi")

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SevaSathi AI",
    description="Multilingual AI assistant for Government Services + MSME Compliance",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Never leak stack traces to the client - beautiful, generic error instead.
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong on our end. Please try again.",
                 "detail": "internal_error"},
    )


app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(services.router)
app.include_router(compliance.router)
app.include_router(documents.router)
app.include_router(dashboard.router)
app.include_router(notifications_router)
app.include_router(profile_router)
app.include_router(health_router)
app.include_router(rag_router)
app.include_router(analytics_router)


@app.get("/")
def root():
    return {"message": "SevaSathi AI backend is running.", "docs": "/docs"}
