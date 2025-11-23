# backend/email_fetcher.py

import imaplib
import email
from backend.utils import decode_mail_header, parse_email_address
from backend.config import IMAP_SERVER

def get_email_body(msg):
    """Extract email body text from message"""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            cdisp = str(part.get("Content-Disposition"))
            if ctype == "text/plain" and "attachment" not in cdisp:
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(errors="ignore")
        # Fallback to any text content
        for part in msg.walk():
            if part.get_content_maintype() == "text":
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(errors="ignore")
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            return payload.decode(errors="ignore")
    return "No plain text body found."

def fetch_emails(email_address, app_password, max_emails=5):
    """Fetch unread emails from Gmail"""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(email_address, app_password)
        mail.select("inbox")

        status, messages = mail.search(None, "UNSEEN")
        if status != "OK":
            mail.logout()
            return []

        msg_ids = messages[0].split()
        if not msg_ids:
            mail.logout()
            return []

        recent_ids = msg_ids[-max_emails:]
        emails_data = []

        for num in reversed(recent_ids):
            status, data = mail.fetch(num, "(RFC822)")
            if status != "OK":
                continue
                
            raw = data[0][1]
            msg = email.message_from_bytes(raw)
            from_header = decode_mail_header(msg.get('From', 'Unknown'))

            emails_data.append({
                'unique_id': num.decode() if isinstance(num, bytes) else str(num),
                'subject': decode_mail_header(msg.get('Subject', 'No Subject')),
                'from_display': from_header,
                'from_reply': parse_email_address(from_header),
                'date': msg.get('Date', 'Unknown'),
                'body': get_email_body(msg)
            })

        mail.logout()
        return emails_data
    except Exception as e:
        raise Exception(f"Failed to fetch emails: {str(e)}")