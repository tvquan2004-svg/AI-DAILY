import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

# We only request read-only access to read emails
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def main():
    print("==================================================================")
    # Highlight the tool action
    print("Gmail OAuth 2.0 Refresh Token Helper")
    print("==================================================================")
    print("This script will guide you through authenticating with Google")
    print("to obtain a refresh token for your personal AI Secretary.")
    print("Prerequisites: You need a client_id and client_secret from Google Cloud Console.")
    print("------------------------------------------------------------------\n")
    
    client_id = input("Enter your Gmail OAuth 2.0 Client ID: ").strip()
    client_secret = input("Enter your Gmail OAuth 2.0 Client Secret: ").strip()
    
    if not client_id or not client_secret:
        print("Error: Both Client ID and Client Secret are required.", file=sys.stderr)
        sys.exit(1)
        
    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"]
        }
    }
    
    try:
        # Run local server to authenticate
        flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
        creds = flow.run_local_server(port=0)
        
        print("\n==================================================================")
        print("Success! Copy and save the following values into your GitHub Secrets:")
        print("==================================================================")
        print(f"GMAIL_CLIENT_ID: {client_id}")
        print(f"GMAIL_CLIENT_SECRET: {client_secret}")
        print(f"GMAIL_REFRESH_TOKEN: {creds.refresh_token}")
        print("==================================================================")
        print("Keep these values safe. Never commit them to version control.")
        
    except Exception as e:
        print(f"\nAuthentication failed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
