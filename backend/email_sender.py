# backend/email_sender.py

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from backend.config import SMTP_SERVER, SMTP_PORT

def send_email(sender, password, receiver, subject, body, attachments=None):
    """Send email reply with optional attachments"""
    try:
        msg = MIMEMultipart()
        msg["From"] = sender
        msg["To"] = receiver
        msg["Subject"] = f"Re: {subject}"

        msg.attach(MIMEText(body, "plain"))

        if attachments:
            for f in attachments:
                try:
                    data = f.read()
                    part = MIMEApplication(data, Name=f.name)
                    part["Content-Disposition"] = f'attachment; filename="{f.name}"'
                    msg.attach(part)
                except Exception as e:
                    print(f"Failed to attach {f.name}: {e}")
                    continue

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)

        return True
    except Exception as e:
        raise Exception(f"Failed to send email: {str(e)}")