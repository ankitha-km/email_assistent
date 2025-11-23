# backend/utils.py

import re
from email.header import decode_header
from email import utils as email_utils

def decode_mail_header(header):
    """Decode email header properly handling encoding"""
    if not header:
        return ""
    parts = decode_header(header)
    decoded = ""
    for part, enc in parts:
        if isinstance(part, bytes):
            decoded += part.decode(enc or "utf-8", errors="ignore")
        else:
            decoded += str(part)
    return decoded.strip()

def validate_email_address(email_addr: str) -> bool:
    """Validate email address format"""
    if not email_addr:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email_addr) is not None

def parse_email_address(from_display: str) -> str:
    """Extract email address from display format"""
    return email_utils.parseaddr(from_display)[1]