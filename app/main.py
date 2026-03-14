from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import Base, SessionLocal, engine
from . import models
from .services.scheduler import start_scheduler


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock Notifier")

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup() -> None:
    start_scheduler()


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    latest_date = db.query(func.max(models.DailySnapshot.date)).scalar()
    snapshots = []
    if latest_date:
        snapshots = (
            db.query(models.DailySnapshot)
            .filter(models.DailySnapshot.date == latest_date)
            .join(models.Ticker)
            .order_by(models.Ticker.rank_in_index)
            .all()
        )
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "snapshots": snapshots,
            "latest_date": latest_date,
        },
    )


@app.get("/alerts", response_class=HTMLResponse)
def alerts(request: Request, db: Session = Depends(get_db)):
    alerts = (
        db.query(models.Alert)
        .join(models.DailySnapshot)
        .join(models.Ticker)
        .order_by(models.Alert.created_at.desc())
        .limit(200)
        .all()
    )
    return templates.TemplateResponse(
        "alerts.html",
        {
            "request": request,
            "alerts": alerts,
        },
    )

