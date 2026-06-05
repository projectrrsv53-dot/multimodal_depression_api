from dotenv import load_dotenv
import os

load_dotenv()

EMAIL_ADDRESS = os.getenv(
    "EMAIL_ADDRESS"
)

EMAIL_PASSWORD = os.getenv(
    "EMAIL_PASSWORD"
)

import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


async def send_email(
        to_email: str,
        subject: str,
        body: str
):

    msg = MIMEMultipart()

    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(
        MIMEText(body, "plain")
    )

    server = smtplib.SMTP(
        "smtp.gmail.com",
        587
    )

    server.starttls()

    server.login(
        EMAIL_ADDRESS,
        EMAIL_PASSWORD
    )

    server.send_message(msg)

    server.quit()


async def send_verification_email(
        to_email: str,
        doctor_name: str
):

    subject = "Doctor Verification Approved"

    body = f"""
Hello Dr. {doctor_name},

Your MindSense doctor account has been verified successfully.

You can now login to the platform.

Regards,
MindSense Team
"""

    await send_email(
        to_email,
        subject,
        body
    )


async def send_rejection_email(
        to_email: str,
        doctor_name: str
):

    subject = "Doctor Verification Rejected"

    body = f"""
Hello Dr. {doctor_name},

Your verification request was rejected.

Please contact admin for more details.

Regards,
MindSense Team
"""

    await send_email(
        to_email,
        subject,
        body
    )