import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Define the scopes required by the application
SCOPES = [
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/gmail.compose'
]

# Use absolute paths relative to this file's directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_PATH = os.path.join(BASE_DIR, 'credentials.json')
TOKEN_PATH = os.path.join(BASE_DIR, 'token.json')

def get_credentials():
    """
    Retrieves credentials from the environment or local files.
    Loads existing credentials from GOOGLE_TOKEN_JSON environment variable first,
    then token.json file if available.
    Otherwise, runs local server auth using credentials.json and generates token.json.
    """
    creds = None

    # 1. Try to load from GOOGLE_TOKEN_JSON environment variable first (cloud deployment)
    if 'GOOGLE_TOKEN_JSON' in os.environ and os.environ['GOOGLE_TOKEN_JSON'].strip():
        try:
            token_info = json.loads(os.environ['GOOGLE_TOKEN_JSON'])
            creds = Credentials.from_authorized_user_info(token_info, SCOPES)
        except Exception as e:
            print(f"Warning: Failed to load GOOGLE_TOKEN_JSON from env: {e}")

    # 2. Fall back to token.json file on disk if not loaded from env
    if not creds and os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except Exception as e:
            print(f"Warning: Failed to load credentials from token.json: {e}")

    # 3. If credentials exist and are expired, refresh them
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            # Save the refreshed token back if we can
            # Note: in ephemeral containers, this might not persist, but it's good practice
            try:
                with open(TOKEN_PATH, 'w') as token_file:
                    token_file.write(creds.to_json())
            except Exception as e:
                # Silently catch write errors in case of read-only filesystems
                pass
        except Exception as e:
            print(f"Warning: Failed to refresh credentials: {e}")
            creds = None

    # 4. If still no valid credentials, run OAuth flow (local desktop flow)
    if not creds or not creds.valid:
        # Check if we can write credentials.json from env if needed for the local flow
        if not os.path.exists(CREDENTIALS_PATH) and 'GOOGLE_CREDENTIALS_JSON' in os.environ and os.environ['GOOGLE_CREDENTIALS_JSON'].strip():
            try:
                with open(CREDENTIALS_PATH, 'w') as f:
                    f.write(os.environ['GOOGLE_CREDENTIALS_JSON'])
            except Exception as e:
                print(f"Warning: Failed to write credentials.json to disk: {e}")

        if not os.path.exists(CREDENTIALS_PATH):
            raise FileNotFoundError(
                f"credentials.json not found at {CREDENTIALS_PATH}.\n"
                "Please download your Google OAuth client secrets file and place it in the server directory."
            )
        
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
        creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        try:
            with open(TOKEN_PATH, 'w') as token_file:
                token_file.write(creds.to_json())
        except Exception as e:
            print(f"Warning: Failed to save refreshed credentials to token.json: {e}")

    return creds

