import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_admin import router as admin_router
from app.api.routes_webhook import router as webhook_router
from app.config import get_settings
from app.db import Base, engine

settings = get_settings()
logging.basicConfig(level=settings.log_level)

app = FastAPI(title=settings.app_name)

# Allow browser-based React admin UI to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get('/health/live')
def live() -> dict:
    return {'status': 'ok'}


@app.get('/health/ready')
def ready() -> dict:
    return {'status': 'ready'}


app.include_router(webhook_router)
app.include_router(admin_router)
