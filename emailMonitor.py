import imaplib
import email
from email.header import decode_header
import re
import os
from phi.agent import Agent
from phi.model.groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ----------------------------
# Configuration
# ----------------------------
IMAP_HOST = "imap.gmail.com"
MAILBOX = "INBOX"

USER_EMAIL ="nvarshitreddy777@gmail.com"
APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
SENDER_TO_WATCH ="varshitreddy777@gmail.com"

# Keywords indicating patching is done
PATCH_KEYWORDS = [
    r"\bpatch(?:ing)?\s*(?:is)?\s*(?:done|complete|finished)\b",
    r"\bpatch\s*applied\b",
    r"\bdeployment\s*complete\b",
    r"\bhotfix\s*applied\b",
    r"\bupdate\s*(?:complete|done)\b",
]
PATCH_REGEX = re.compile("|".join(PATCH_KEYWORDS), flags=re.IGNORECASE)

# ----------------------------
# Helper functions
# ----------------------------
def decode_mime_words(s):
    if not s:
        return ""
    decoded_parts = decode_header(s)
    parts = []
    for text, charset in decoded_parts:
        if isinstance(text, bytes):
            try:
                parts.append(text.decode(charset or "utf-8", errors="ignore"))
            except Exception:
                parts.append(text.decode("utf-8", errors="ignore"))
        else:
            parts.append(text)
    return "".join(parts)

def get_email_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in part.get("Content-Disposition", ""):
                try:
                    return part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="ignore")
                except Exception:
                    return str(part.get_payload(decode=True))
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                try:
                    return part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="ignore")
                except Exception:
                    return str(part.get_payload(decode=True))
        return ""
    else:
        try:
            return msg.get_payload(decode=True).decode(msg.get_content_charset() or "utf-8", errors="ignore")
        except Exception:
            return str(msg.get_payload(decode=True) or "")

def process_message_bytes(raw_bytes):
    msg = email.message_from_bytes(raw_bytes)
    subj = decode_mime_words(msg.get("Subject", ""))
    from_ = decode_mime_words(msg.get("From", ""))
    body = get_email_body(msg)
    return subj, from_, body

# ----------------------------
# Agentic tool function
# ----------------------------
def check_inbox_for_patching(max_emails: int = 10) -> str:
    """Fetch latest emails from a sender and detect patching."""
    try:
        imap = imaplib.IMAP4_SSL(IMAP_HOST)
        imap.login(USER_EMAIL, APP_PASSWORD)
        imap.select(MAILBOX)

        status, data = imap.search(None, f'(FROM "{SENDER_TO_WATCH}")')
        if status != "OK":
            return "Failed to search emails."

        email_uids = data[0].split()[-max_emails:]
        results = []

        for uid in email_uids:
            fetch_status, fetch_data = imap.fetch(uid, "(RFC822)")
            if fetch_status != "OK":
                continue
            raw_email = fetch_data[0][1]
            subject, sender, body = process_message_bytes(raw_email)
            text_to_check = " ".join([subject or "", body or ""])
            results.append({
                "subject": subject,
                "sender": sender,
                "patching_done": bool(PATCH_REGEX.search(text_to_check)),
                "snippet": body[:300]
            })
            # mark email as seen
            imap.store(uid, '+FLAGS', '(\\Seen)')

        imap.logout()
        if not results:
            return "No emails found from the monitored sender."
        return str(results)

    except Exception as e:
        return f"Error checking inbox: {e}"

# ----------------------------
# Create the Agent
# ----------------------------
agent = Agent(
    tools=[check_inbox_for_patching],
    show_tool_calls=True,
    markdown=True,
    model=Groq(
        id="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    )
)

# ----------------------------
# Example query
# ----------------------------
agent.print_response(
    "Check my inbox for emails from the monitored sender and tell me if patching is done.",
    stream=True
)
