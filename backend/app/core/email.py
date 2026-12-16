"""Sending email (Episode 033).
For now the "email" is written to the server terminal: perfect for development,
no SMTP account needed. A real provider comes in the deployment phase: only
this one function will change, nothing that calls it.
"""
import logging

from .config import settings

logger = logging.getLogger("shopsphere.email")

def send_email(to: str, subject: str, body: str) -> None:
    if settings.environment == "production":
        # Never print reset links into production logs.
        logger.error("No email provider configured: email to user not sent")
        return
    logger.info("DEV EMAIL to=%s subject=%s\n%s", to, subject, body)