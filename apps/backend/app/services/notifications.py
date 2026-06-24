# apps/backend/app/services/notifications.py

import os
import smtplib
import logging
import uuid
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Dict, Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.notifications import NotificationEvent, NotificationTemplate, Notification, NotificationDelivery
from app.models.auth import User
from app.core.config import settings

logger = logging.getLogger("app.notifications")

# HTML Template templates map
DEFAULT_TEMPLATES = {
    "welcome": {
        "subject": "Welcome to Bharat Heritage Preservation Platform!",
        "html": "<html><body><h2>Namaste {display_name},</h2><p>Welcome to the Heritage Exploration platform. Your account is active.</p></body></html>",
        "plain": "Namaste {display_name},\nWelcome to the Heritage Exploration platform. Your account is active."
    },
    "contribution_submitted": {
        "subject": "Contribution Proposal Submitted: {title}",
        "html": "<html><body><h2>Hello,</h2><p>Your contribution proposal <b>{title}</b> has been received and is queued for verification review.</p></body></html>",
        "plain": "Hello,\nYour contribution proposal '{title}' has been received and is queued for verification review."
    },
    "contribution_approved": {
        "subject": "Contribution Approved: {title}",
        "html": "<html><body><h2>Congratulations!</h2><p>Your proposed update for <b>{title}</b> was reviewed and approved by moderators.</p></body></html>",
        "plain": "Congratulations!\nYour proposed update for '{title}' was reviewed and approved by moderators."
    },
    "contribution_rejected": {
        "subject": "Contribution Update: {title}",
        "html": "<html><body><h2>Hello,</h2><p>Your proposed update for <b>{title}</b> was rejected. Reason: {reason}</p></body></html>",
        "plain": "Hello,\nYour proposed update for '{title}' was rejected. Reason: {reason}"
    },
    "review_assignment": {
        "subject": "Review Assignment Alert",
        "html": "<html><body><h2>Hello Researcher,</h2><p>A new contribution has been assigned to you for verification auditing. Details: {title}</p></body></html>",
        "plain": "Hello Researcher,\nA new contribution has been assigned to you for verification auditing. Details: {title}"
    },
    "verification_request": {
        "subject": "Verification Evidence Requested: {title}",
        "html": "<html><body><h2>Hello,</h2><p>Moderators have requested addition evidence for your contribution <b>{title}</b>. Details: {comments}</p></body></html>",
        "plain": "Hello,\nModerators have requested addition evidence for your contribution '{title}'. Details: {comments}"
    },
    "publication_notice": {
        "subject": "Heritage Asset Published: {title}",
        "html": "<html><body><h2>Live Alert!</h2><p>Your approved proposal for <b>{title}</b> is now published live on the public maps registry.</p></body></html>",
        "plain": "Live Alert!\nYour approved proposal for '{title}' is now published live on the public maps registry."
    },
    "password_reset": {
        "subject": "Reset Password Request",
        "html": "<html><body><h2>Reset Your Password</h2><p>Click the link below to reset your password. Token: {reset_token}</p></body></html>",
        "plain": "Reset Your Password\nCopy and paste this token to reset your password: {reset_token}"
    },
    "security_alert": {
        "subject": "Security Alert: New Sign-in Detected",
        "html": "<html><body><h2>Security Alert</h2><p>A new sign-in was detected on your account at {timestamp}. If this was not you, please secure your credentials immediately.</p></body></html>",
        "plain": "Security Alert\nA new sign-in was detected on your account at {timestamp}. If this was not you, please secure your credentials immediately."
    }
}

class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # Helper to register an event in the system
    async def trigger_event(self, event_type: str, payload: dict) -> NotificationEvent:
        logger.info(f"Triggering event: {event_type}")
        evt = NotificationEvent(
            id=uuid.uuid4(),
            event_type=event_type,
            payload=payload,
            processed=False
        )
        self.db.add(evt)
        await self.db.commit()
        return evt

    # Create template helper if not exists
    async def seed_templates(self):
        for name, data in DEFAULT_TEMPLATES.items():
            stmt = select(NotificationTemplate).where(NotificationTemplate.name == name)
            res = await self.db.execute(stmt)
            if not res.scalars().first():
                tpl = NotificationTemplate(
                    id=uuid.uuid4(),
                    name=name,
                    subject_template=data["subject"],
                    html_template=data["html"],
                    plain_template=data["plain"]
                )
                self.db.add(tpl)
        await self.db.commit()

class EmailSenderService:
    @staticmethod
    def send_email(to_email: str, subject: str, html_body: str, plain_body: str) -> bool:
        """
        Sends an HTML email with a plain text fallback.
        Uses standard smtplib. If SMTP settings are missing, logs the mail contents as mock fallback.
        """
        smtp_host = os.getenv("SMTP_HOST")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER")
        smtp_password = os.getenv("SMTP_PASSWORD")
        from_email = os.getenv("FROM_EMAIL", "no-reply@fittree.org")

        if not smtp_host or not smtp_user:
            logger.info(f"[MOCK EMAIL SENDER] To: {to_email} | Subject: {subject}")
            logger.info(f"[MOCK EMAIL SENDER] Plain Body: {plain_body}")
            return True

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = from_email
            msg["To"] = to_email

            part1 = MIMEText(plain_body, "plain")
            part2 = MIMEText(html_body, "html")
            msg.attach(part1)
            msg.attach(part2)

            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.sendmail(from_email, to_email, msg.as_string())
            logger.info(f"Email sent successfully to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
