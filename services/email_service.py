import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging
import re
from datetime import datetime
import config

logger = logging.getLogger(__name__)

def send_email(briefing_content: str) -> bool:
    """
    Sends the daily AI briefing email to the configured Gmail address.
    """
    if not (config.GMAIL_USER and config.GMAIL_APP_PASSWORD):
        logger.warning("Gmail User or App Password not configured. Skipping email notification.")
        return False

    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo(config.TIMEZONE)
    except ImportError:
        from datetime import timezone, timedelta
        # Fallback to config.TIMEZONE offset or default to UTC+7
        tz = timezone(timedelta(hours=7))

    date_str = datetime.now(tz).strftime("%Y-%m-%d")
    subject = f"☀️ Morning AI Briefing - {date_str}"

    # Convert newlines to HTML line breaks for the HTML body
    formatted_html_content = briefing_content.replace("\n", "<br>")

    # Clean HTML styling for the email
    html_template = f"""
    <html>
      <head>
        <style>
          body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #333333;
            max-width: 650px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f9f9f9;
          }}
          .container {{
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
          }}
          a {{
            color: #1a0dab;
            text-decoration: none;
          }}
          a:hover {{
            text-decoration: underline;
          }}
        </style>
      </head>
      <body>
        <div class="container">
          {formatted_html_content}
        </div>
      </body>
    </html>
    """

    # Generate a plain-text version fallback by stripping HTML tags
    plain_text_fallback = re.sub(r'<[^>]+>', '', briefing_content)

    # Construct the email
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config.GMAIL_USER
    msg["To"] = config.GMAIL_USER

    msg.attach(MIMEText(plain_text_fallback, "plain", "utf-8"))
    msg.attach(MIMEText(html_template, "html", "utf-8"))

    try:
        logger.info(f"Connecting to smtp.gmail.com:465 via SSL...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            logger.info("Logging in to Gmail SMTP server...")
            server.login(config.GMAIL_USER, config.GMAIL_APP_PASSWORD)
            logger.info(f"Sending email from {config.GMAIL_USER} to {config.GMAIL_USER}...")
            server.sendmail(config.GMAIL_USER, config.GMAIL_USER, msg.as_string())
            logger.info("Email sent successfully!")
            return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False
