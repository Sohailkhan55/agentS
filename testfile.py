import imaplib, os
from dotenv import load_dotenv

load_dotenv()
imap_host = "imap.gmail.com"
email_user = "nvarshitreddy777@gmail.com"
password = os.getenv("EMAIL_APP_PASSWORD")

imap = imaplib.IMAP4_SSL(imap_host)
try:
    imap.login(email_user, password)
    print("Login successful!")
except Exception as e:
    print("Login failed:", e)
finally:
    imap.logout()
