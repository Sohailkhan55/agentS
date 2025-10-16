# inboxAgent.py
import imaplib
import email
from email.header import decode_header
import os
import time
import pandas as pd
from dotenv import load_dotenv
from io import BytesIO

load_dotenv()

IMAP_SERVER = "imap.gmail.com"
EMAIL_ACCOUNT = os.getenv("GMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
TRIGGER_SUBJECT = "Patching Servers"


def extract_excel_from_email(msg):
    """Extracts Excel attachment from an email message."""
    for part in msg.walk():
        if part.get_content_disposition() == "attachment":
            filename = part.get_filename()
            if filename and filename.endswith((".xls", ".xlsx")):
                print(f"📎 Found Excel attachment: {filename}")
                file_data = part.get_payload(decode=True)

                # Read directly into pandas DataFrame
                df = pd.read_excel(BytesIO(file_data))
                # Normalize column names (strip spaces)
                df.columns = df.columns.str.strip()

                # Convert datetime columns
                if "Patching Start" in df.columns:
                    df["Patching Start"] = pd.to_datetime(df["Patching Start"], errors='coerce')
                if "Patching End" in df.columns:
                    df["Patching End"] = pd.to_datetime(df["Patching End"], errors='coerce')

                print("\n📊 Extracted Excel Data:\n")
                print(df.to_string(index=False))
                return df
    print("⚠️ No Excel attachment found in the email.")
    return None


def check_inbox_for_subject(subject_keyword):
    """Checks Gmail inbox for a specific subject and returns Excel contents if found."""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_ACCOUNT, EMAIL_PASSWORD)
        mail.select("inbox")

        # Search for unread emails with the subject
        status, messages = mail.search(None, '(UNSEEN SUBJECT "{}")'.format(subject_keyword))
        mail_ids = messages[0].split()

        if mail_ids:
            latest_email_id = mail_ids[-1]
            status, msg_data = mail.fetch(latest_email_id, "(RFC822)")
            raw_msg = msg_data[0][1]
            msg = email.message_from_bytes(raw_msg)
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or "utf-8")

            print(f"📩 New email detected with subject: {subject}")

            df = extract_excel_from_email(msg)
            mail.logout()
            return df
        else:
            mail.logout()
            return None
    except Exception as e:
        print(f"❌ Inbox check failed: {e}")
        return None


def monitor_inbox(callback_fn, poll_interval=60):
    """Continuously monitor inbox and call callback when trigger email arrives."""
    print("📥 Inbox Agent: Monitoring inbox for 'Patching Servers'...")

    while True:
        df = check_inbox_for_subject(TRIGGER_SUBJECT)
        if df is not None:
            print("\n✅ Trigger email with Excel attachment detected!")
            callback_fn(df)
            break
        time.sleep(poll_interval)
