import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

import config
import state


def send_update_email(product_name: str, version: str, changelog_text: Optional[str], changelog_url: Optional[str]) -> None:
    recipients = state.get_mail_recipients()
    if not recipients:
        return
    if not config.SMTP_HOST:
        raise RuntimeError("SMTP_HOST nie jest ustawiony w .env")

    subject = f"[Insoft] Nowa wersja: {product_name} {version}"

    body = changelog_text or "Brak jeszcze opisu zmian na stronie partnerskiej insoft."
    link_html = f'<p><a href="{changelog_url}">Zobacz szczegóły na stronie partnerskiej</a></p>' if changelog_url else ""

    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif;">
        <h2>{product_name} — nowa wersja {version}</h2>
        <p>{body}</p>
        {link_html}
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config.MAIL_FROM
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(html, "html", "utf-8"))

    encryption = config.SMTP_ENCRYPTION
    if encryption == "ssl" or config.SMTP_PORT == 465:
        with smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, timeout=30) as server:
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.MAIL_FROM, recipients, msg.as_string())
    else:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=30) as server:
            if encryption == "starttls":
                server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.MAIL_FROM, recipients, msg.as_string())
