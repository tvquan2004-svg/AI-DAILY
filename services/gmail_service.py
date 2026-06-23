import base64
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import config

logger = logging.getLogger(__name__)

def get_gmail_service():
    """Initializes the Gmail API service using OAuth refresh token credentials."""
    if not (config.GMAIL_CLIENT_ID and config.GMAIL_CLIENT_SECRET and config.GMAIL_REFRESH_TOKEN):
        logger.warning("Gmail credentials are not fully configured. Gmail service will be skipped.")
        return None
    
    try:
        credentials = Credentials(
            token=None,  # Client library will automatically refresh
            refresh_token=config.GMAIL_REFRESH_TOKEN,
            client_id=config.GMAIL_CLIENT_ID,
            client_secret=config.GMAIL_CLIENT_SECRET,
            token_uri="https://oauth2.googleapis.com/token",
        )
        return build("gmail", "v1", credentials=credentials)
    except Exception as e:
        logger.error(f"Failed to initialize Gmail client: {e}")
        return None

def _extract_body_text(payload):
    """Recursively parses email parts to extract plain text body."""
    body_data = ""
    
    # Check mimeType
    mime_type = payload.get("mimeType", "")
    
    # If it is plain text, decode it
    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data")
        if data:
            try:
                # Gmail base64 uses urlsafe encoding
                body_data = base64.urlsafe_b64decode(data.encode("UTF-8")).decode("UTF-8", errors="ignore")
            except Exception as e:
                logger.warning(f"Error decoding text part: {e}")
        return body_data

    # If it is a multipart email, look inside its parts
    parts = payload.get("parts", [])
    for part in parts:
        part_text = _extract_body_text(part)
        if part_text:
            body_data += part_text + "\n"
            
    # If no text/plain was found and it's text/html, we can extract html text (but plain is preferred)
    if not body_data and mime_type == "text/html":
        data = payload.get("body", {}).get("data")
        if data:
            try:
                body_data = base64.urlsafe_b64decode(data.encode("UTF-8")).decode("UTF-8", errors="ignore")
                # Simple HTML tag stripping for text extraction
                import re
                body_data = re.sub(r"<[^>]+>", "", body_data)
                body_data = "\n".join([line.strip() for line in body_data.splitlines() if line.strip()])
            except Exception as e:
                logger.warning(f"Error decoding html part: {e}")
                
    return body_data

def fetch_unread_emails():
    """
    Fetches unread emails from the inbox.
    Returns a list of dicts: [{'sender': ..., 'subject': ..., 'snippet': ..., 'body': ..., 'date': ...}]
    """
    service = get_gmail_service()
    if not service:
        return []
        
    try:
        # Search query: unread messages in inbox
        query = "is:unread label:INBOX"
        results = service.users().messages().list(userId="me", q=query, maxResults=config.MAX_EMAILS).execute()
        messages = results.get("messages", [])
        
        emails = []
        for msg in messages:
            msg_id = msg["id"]
            # Fetch full message payload
            message_details = service.users().messages().get(userId="me", id=msg_id, format="full").execute()
            
            payload = message_details.get("payload", {})
            headers = payload.get("headers", [])
            
            # Extract basic headers
            subject = "No Subject"
            sender = "Unknown Sender"
            date = "Unknown Date"
            for header in headers:
                name = header.get("name", "").lower()
                if name == "subject":
                    subject = header.get("value")
                elif name == "from":
                    sender = header.get("value")
                elif name == "date":
                    date = header.get("value")
            
            snippet = message_details.get("snippet", "")
            
            # Extract plain text content
            body = _extract_body_text(payload)
            if not body:
                body = snippet  # Fallback to snippet
                
            # Truncate body if it is too long to prevent bloating the LLM prompt
            max_body_length = 500
            if len(body) > max_body_length:
                body = body[:max_body_length] + "..."
                
            emails.append({
                "id": msg_id,
                "sender": sender,
                "subject": subject,
                "date": date,
                "snippet": snippet,
                "body": body
            })
            
        logger.info(f"Successfully fetched {len(emails)} unread emails.")
        return emails
        
    except Exception as e:
        logger.error(f"Error fetching unread emails: {e}")
        return []
