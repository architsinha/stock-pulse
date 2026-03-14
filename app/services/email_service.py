import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from ..config import settings


def send_email(subject: str, html_body: str) -> None:
    if not settings.EMAIL_FROM or not settings.EMAIL_TO:
        # No email configuration; silently skip for now
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = settings.EMAIL_TO

    part_html = MIMEText(html_body, "html")
    msg.attach(part_html)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        if settings.SMTP_USERNAME:
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.sendmail(
            settings.EMAIL_FROM,
            [addr.strip() for addr in settings.EMAIL_TO.split(",") if addr.strip()],
            msg.as_string(),
        )

