"""
STEP 5 - Read your inbox   (the agent's PERCEIVE part)
Logs in to your inbox in READ-ONLY mode and lists your 5 newest emails.
Nothing is deleted, moved, or marked as read.

Run it:   Windows:  python step5_read_inbox.py
          Mac:      python3 step5_read_inbox.py
"""
import email
import imaplib
import re
from email.header import decode_header, make_header

import settings


def connect():
    """Open the inbox read-only. Every email gets a number (UID) that only goes up."""
    if not settings.EMAIL_ADDRESS or not settings.EMAIL_APP_PASSWORD:
        raise SystemExit("Fill in EMAIL_ADDRESS and EMAIL_APP_PASSWORD in settings.py first.")
    box = imaplib.IMAP4_SSL(settings.IMAP_SERVER, 993, timeout=30)
    try:
        box.login(settings.EMAIL_ADDRESS, settings.EMAIL_APP_PASSWORD.replace(" ", ""))
    except imaplib.IMAP4.error:
        raise SystemExit("Login failed. Use your 16-letter Gmail APP PASSWORD, not your normal password.")
    box.select("INBOX", readonly=True)
    return box


def all_uids(box):
    _, data = box.uid("search", None, "ALL")
    return [int(u) for u in data[0].split()]


def clean(text):
    try:
        return str(make_header(decode_header(text or "")))
    except Exception:
        return text or ""


def body_text(msg):
    """Find the readable text inside an email (emails can contain plain text, HTML, attachments...)."""
    html = ""
    for part in msg.walk():
        if part.get_filename():
            continue   # skip attachments
        payload = part.get_payload(decode=True)
        if not payload:
            continue
        text = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        if part.get_content_type() == "text/plain":
            return text
        if part.get_content_type() == "text/html" and not html:
            html = re.sub(r"<[^>]+>", " ", text)   # strip HTML tags
    return re.sub(r"\s+", " ", html).strip()


def read_email(box, uid):
    _, data = box.uid("fetch", str(uid), "(BODY.PEEK[])")   # PEEK = don't mark as read
    msg = email.message_from_bytes(data[0][1])
    return {"uid": uid, "from": clean(msg["From"]), "subject": clean(msg["Subject"]), "body": body_text(msg)}


def emails_after(last_uid):
    """Return every email newer than last_uid (used by the agent in Step 7)."""
    box = connect()
    try:
        return [read_email(box, uid) for uid in all_uids(box) if uid > last_uid]
    finally:
        box.logout()


def newest_uid():
    box = connect()
    try:
        uids = all_uids(box)
        return max(uids) if uids else 0
    finally:
        box.logout()


if __name__ == "__main__":
    print(f"\nConnecting to {settings.IMAP_SERVER} as {settings.EMAIL_ADDRESS} ...")
    box = connect()
    uids = all_uids(box)
    print(f"Connected! Your inbox has {len(uids)} emails. The 5 newest:\n")
    for uid in reversed(uids[-5:]):
        e = read_email(box, uid)
        print(f"  #{uid:<6} {e['from'][:35]:<35}  {e['subject'][:50]}")
    box.logout()
    print("\nNumbers like #1234 are each email's ID. The agent remembers the last one it saw.\n")
