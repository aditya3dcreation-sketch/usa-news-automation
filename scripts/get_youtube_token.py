"""One-time helper: run on YOUR computer to get a YouTube refresh token.

1. Google Cloud Console -> new project -> enable "YouTube Data API v3".
2. OAuth consent screen -> External -> add yourself as a test user.
3. Credentials -> Create OAuth client ID -> "Desktop app" -> download JSON
   as client_secret.json next to this script.
4. pip install google-auth-oauthlib && python scripts/get_youtube_token.py
5. Copy the three printed values into GitHub -> Settings -> Secrets -> Actions.
"""
import json
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

secret = Path(__file__).with_name("client_secret.json")
flow = InstalledAppFlow.from_client_secrets_file(
    str(secret), scopes=["https://www.googleapis.com/auth/youtube.upload"])
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
info = json.loads(secret.read_text())["installed"]
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
