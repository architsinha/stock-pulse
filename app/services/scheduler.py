from datetime import date

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from ..config import settings
from ..db import SessionLocal
from .. import models
from .email_service import send_email
from .market_data import fetch_ticker_snapshot
from .reporting import build_daily_report_html


scheduler = BackgroundScheduler()


def daily_job() -> None:
    db: Session = SessionLocal()
    try:
        index = (
            db.query(models.Index)
            .filter(models.Index.name == settings.ACTIVE_INDEX)
            .first()
        )
        if not index:
            # Nothing configured yet
            return

        tickers = (
            db.query(models.Ticker)
            .filter(
                models.Ticker.index_id == index.id,
                models.Ticker.is_active.is_(True),
            )
            .order_by(models.Ticker.rank_in_index)
            .limit(settings.TOP_N)
            .all()
        )

        today = date.today()
        snapshots = []
        alerts = []

        for t in tickers:
            data = fetch_ticker_snapshot(t.symbol)
            if not data:
                continue

            snap = models.DailySnapshot(
                ticker_id=t.id,
                date=today,
                **data,
            )
            db.add(snap)
            db.flush()  # assign ID

            if snap.pct_change_vs_prev_close is not None and (
                snap.pct_change_vs_prev_close <= -2.0
            ):
                alerts.append(
                    models.Alert(
                        snapshot_id=snap.id,
                        type="DAILY_DROP",
                        threshold=-2.0,
                        actual_value=snap.pct_change_vs_prev_close,
                    )
                )

            if snap.pct_change_vs_6m is not None and (
                abs(snap.pct_change_vs_6m) >= 10.0
            ):
                alerts.append(
                    models.Alert(
                        snapshot_id=snap.id,
                        type="SIX_MONTH_MOVE",
                        threshold=10.0,
                        actual_value=snap.pct_change_vs_6m,
                    )
                )

            snapshots.append(snap)

        for a in alerts:
            db.add(a)

        db.commit()

        if snapshots:
            html = build_daily_report_html(snapshots, alerts)
            send_email(
                subject=f"Daily Stock Report {today.isoformat()}",
                html_body=html,
            )
    finally:
        db.close()


def start_scheduler() -> None:
    # Avoid double scheduling on reload
    if not scheduler.get_jobs():
        # Adjust hour/minute to your local preference (24h format)
        scheduler.add_job(daily_job, "cron", hour=17, minute=0)
        scheduler.start()

