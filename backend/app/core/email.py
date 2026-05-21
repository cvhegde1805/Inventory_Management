"""Email service using direct smtplib — more reliable than fastapi-mail."""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


async def send_email(to: str, subject: str, body: str) -> bool:
    """Send an HTML email using smtplib directly."""
    if not settings.MAIL_USERNAME or not settings.MAIL_PASSWORD:
        logger.warning("Email not configured — MAIL_USERNAME or MAIL_PASSWORD is empty")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.MAIL_FROM or settings.MAIL_USERNAME
        msg["To"] = to
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP(settings.MAIL_SERVER, settings.MAIL_PORT) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(settings.MAIL_USERNAME, settings.MAIL_PASSWORD)
            server.sendmail(settings.MAIL_USERNAME, to, msg.as_string())

        logger.info("Email sent successfully to %s: %s", to, subject)
        return True

    except Exception as e:
        logger.error("Failed to send email to %s: %s", to, str(e))
        return False


async def send_password_reset_email(to: str, username: str, token: str) -> bool:
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    body = f"""
    <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
    <div style="background:#2563eb;padding:20px;border-radius:8px 8px 0 0">
        <h1 style="color:white;margin:0">Password Reset</h1>
    </div>
    <div style="padding:24px;border:1px solid #e5e7eb;border-radius:0 0 8px 8px">
        <p>Hi <strong>{username}</strong>,</p>
        <p>You requested a password reset. Click the button below to set a new password.</p>
        <p>This link expires in <strong>1 hour</strong>.</p>
        <a href="{reset_url}"
           style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;
                  border-radius:6px;text-decoration:none;font-weight:bold;margin:16px 0">
            Reset My Password
        </a>
        <p style="color:#6b7280;font-size:14px">
            If you did not request this, ignore this email. Your password will not change.
        </p>
        <p style="color:#6b7280;font-size:12px">
            Or copy this link: {reset_url}
        </p>
    </div>
    </body></html>
    """
    return await send_email(to, "Reset Your Inventory Manager Password", body)


async def send_verification_email(to: str, username: str, token: str) -> bool:
    verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    body = f"""
    <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
    <div style="background:#2563eb;padding:20px;border-radius:8px 8px 0 0">
        <h1 style="color:white;margin:0">Verify Your Email</h1>
    </div>
    <div style="padding:24px;border:1px solid #e5e7eb;border-radius:0 0 8px 8px">
        <p>Hi <strong>{username}</strong>,</p>
        <p>Please verify your email address to complete registration.</p>
        <a href="{verify_url}"
           style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;
                  border-radius:6px;text-decoration:none;font-weight:bold;margin:16px 0">
            Verify Email
        </a>
        <p style="color:#6b7280;font-size:14px">This link expires in 24 hours.</p>
        <p style="color:#6b7280;font-size:12px">Or copy: {verify_url}</p>
    </div>
    </body></html>
    """
    return await send_email(to, "Verify Your Email — Inventory Manager", body)


async def send_low_stock_alert_email(to: str, items: list) -> bool:
    rows = "".join([
        f"<tr><td style='padding:8px;border-bottom:1px solid #eee'>{i['name']}</td>"
        f"<td style='padding:8px;border-bottom:1px solid #eee'>{i['sku']}</td>"
        f"<td style='padding:8px;border-bottom:1px solid #eee;color:#dc2626'>"
        f"{i['quantity']}</td></tr>"
        for i in items
    ])
    body = f"""
    <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto">
    <div style="background:#dc2626;padding:20px;border-radius:8px 8px 0 0">
        <h1 style="color:white;margin:0">⚠️ Low Stock Alert</h1>
    </div>
    <div style="padding:24px;border:1px solid #e5e7eb;border-radius:0 0 8px 8px">
        <p>The following items are running low:</p>
        <table style="width:100%;border-collapse:collapse">
        <tr style="background:#f3f4f6">
            <th style="padding:8px;text-align:left">Name</th>
            <th style="padding:8px;text-align:left">SKU</th>
            <th style="padding:8px;text-align:left">Qty</th>
        </tr>
        {rows}
        </table>
        <p style="margin-top:16px">Please restock these items soon.</p>
    </div>
    </body></html>
    """
    return await send_email(to, "⚠️ Low Stock Alert — Inventory Manager", body)