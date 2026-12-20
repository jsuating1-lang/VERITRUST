from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import ALLOWED_ORIGINS
from app.database.db import init_db
from app.routes import url_scan, sms_scan, media_scan, history

app = FastAPI(title="VeriTrust API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS if ALLOWED_ORIGINS else ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def health_check():
    return {"status": "ok", "service": "VeriTrust API"}


app.include_router(url_scan.router)
app.include_router(sms_scan.router)
app.include_router(media_scan.router)
app.include_router(history.router)
