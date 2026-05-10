"""
Email utility for account verification and password reset.
"""
import logging
import secrets
import smtplib
import string
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from rpi import config as cfg

log = logging.getLogger(__name__)


def generate_verification_code(length: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_reset_token(length: int = 32) -> str:
    return secrets.token_urlsafe(length)


def _send_email(recipient: str, subject: str, html_body: str) -> bool:
    if not cfg.SENDER_EMAIL or not cfg.SENDER_PASSWORD:
        log.warning("Email configuration is incomplete. Cannot send email.")
        return False

    try:
        message = MIMEMultipart('alternative')
        message['Subject'] = subject
        message['From'] = cfg.SENDER_EMAIL
        message['To'] = recipient
        message.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP(cfg.SMTP_SERVER, cfg.SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(cfg.SENDER_EMAIL, cfg.SENDER_PASSWORD)
            smtp.send_message(message)

        log.info("Sent email to %s subject=%s", recipient, subject)
        return True
    except Exception as exc:
        log.error("Failed to send email to %s: %s", recipient, exc)
        return False


def send_verification_email(email: str, verification_code: str, username: str) -> bool:
    subject = "ParkSense AI – Account Verification"
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #222;">
        <h2>Account Verification</h2>
        <p>Hello <strong>{username}</strong>,</p>
        <p>Thank you for creating an account on ParkSense AI.</p>
        <p>Please enter the verification code below to activate your account:</p>
        <div style="background:#f4f4f4;padding:18px 24px;border-radius:8px;display:inline-block;font-size:22px;letter-spacing:4px;">
          {verification_code}
        </div>
        <p>This code expires in one hour.</p>
        <p>If you did not request this email, please ignore it.</p>
        <hr>
        <p style="font-size:12px;color:#666;">{cfg.APP_URL}</p>
      </body>
    </html>
    """
    return _send_email(email, subject, html_body)


def send_password_reset_email(email: str, username: str, reset_token: str) -> bool:
    reset_link = f"{cfg.APP_URL}/reset-password?token={reset_token}"
    subject = "ParkSense AI – Password Reset"
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #222;">
        <h2>Password Reset Request</h2>
        <p>Hello <strong>{username}</strong>,</p>
        <p>Click the button below to reset your password:</p>
        <div style="margin:24px 0;text-align:center;">
          <a href="{reset_link}" style="background:#007bff;color:#fff;padding:12px 24px;border-radius:8px;text-decoration:none;">Reset Password</a>
        </div>
        <p>If the button does not work, copy and paste this link into your browser:</p>
        <p style="word-break:break-all;color:#555;">{reset_link}</p>
        <p>This link expires in one hour.</p>
        <hr>
        <p style="font-size:12px;color:#666;">{cfg.APP_URL}</p>
      </body>
    </html>
    """
    return _send_email(email, subject, html_body)
