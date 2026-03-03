"""
send_email.py – Sender HTML-e-post via Gmail SMTP.
Krever Gmail App-passord i .env (EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT).
"""
import os, smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
load_dotenv()

def send_email(subject: str, html_body: str, recipient: str | None = None) -> bool:
    sender = os.getenv("EMAIL_SENDER", "")
    password = os.getenv("EMAIL_PASSWORD", "")
    recipient = recipient or os.getenv("EMAIL_RECIPIENT", sender)
    if not sender or not password:
        print("  ⚠ EMAIL_SENDER/EMAIL_PASSWORD mangler i .env")
        return False
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"KryptoBot <{sender}>"
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html", "utf-8"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.sendmail(sender, [recipient], msg.as_string())
        print(f"  ✅ E-post sendt til {recipient}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("  ❌ Auth feilet – bruk Gmail App-passord.")
        return False
    except Exception as e:
        print(f"  ❌ Feil: {e}")
        return False

if __name__ == "__main__":
    html = "<html><body><h1>🪙 KryptoBot Test</h1><p>SMTP OK!</p></body></html>"
    send_email("KryptoBot – Test", html)
