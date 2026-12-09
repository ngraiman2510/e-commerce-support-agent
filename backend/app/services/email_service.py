import logging
import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BACKEND_DIR / ".env")


def send_support_email(subject: str, body: str) -> dict:
    result = None

    try:
        smtp_host = os.getenv("SMTP_HOST")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        if not 1 <= smtp_port <= 65535:
            raise ValueError("SMTP_PORT must be between 1 and 65535.")

        smtp_username = os.getenv("SMTP_USERNAME")
        smtp_password = os.getenv("SMTP_PASSWORD")

        support_email = os.getenv("SUPPORT_EMAIL")

        if not smtp_host or not smtp_username or not smtp_password or not support_email:
            raise ValueError("SMTP configuration is incomplete.")

        message = EmailMessage()

        message["From"] = smtp_username
        message["To"] = support_email
        message["Subject"] = subject

        message.set_content(body)

        ssl_context = ssl.create_default_context()

        with smtplib.SMTP(host=smtp_host, port=smtp_port, timeout=30) as server:
            server.ehlo()

            server.starttls(context=ssl_context)

            server.ehlo()

            server.login(smtp_username, smtp_password)

            # Record the send outcome before the SMTP context manager sends QUIT.
            try:
                server.send_message(message)
            except Exception as exc:
                logger.warning("SMTP send encountered %s.", type(exc).__name__)
                if isinstance(
                    exc,
                    (
                        smtplib.SMTPSenderRefused,
                        smtplib.SMTPRecipientsRefused,
                        smtplib.SMTPDataError,
                    ),
                ):
                    result = {
                        "status": "error",
                        "message": "Email rejected by SMTP server.",
                    }
                elif isinstance(exc, smtplib.SMTPNotSupportedError):
                    result = {
                        "status": "error",
                        "message": "SMTP server lacks required email support.",
                    }
                else:
                    result = {
                        "status": "unknown",
                        "message": "SMTP acceptance could not be confirmed.",
                    }
            else:
                result = {
                    "status": "success",
                    "message": "Email accepted by SMTP server.",
                }

    except Exception as exc:
        if result is None:
            logger.warning("SMTP setup encountered %s.", type(exc).__name__)
            return {"status": "error", "message": "Email transmission could not begin."}
        logger.warning("SMTP cleanup encountered %s.", type(exc).__name__)

    return result
